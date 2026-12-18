"""Retry failed 3D conformer generation with checkpointed, structure-preserving settings."""

from __future__ import annotations

import csv
import gzip
import json
import time
from collections import Counter
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdDistGeom


rdBase.DisableLog("rdApp.warning")
rdBase.DisableLog("rdApp.error")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
QUEUE = BASE / "output" / "chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz"
SEED = 20261216


def atomic_json(path: Path, data: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(path)


def load_queue_rows(wanted: set[str], queue_path: Path) -> dict[str, dict[str, str]]:
    found = {}
    with gzip.open(queue_path, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            chembl_id = row["molecule_chembl_id"]
            if chembl_id in wanted:
                found[chembl_id] = row
                if len(found) == len(wanted):
                    break
    return found


def try_embedding(row: dict[str, str], queue_index: int) -> tuple[Chem.Mol | None, dict]:
    strategies = [
        {"use_random_coordinates": False, "max_iterations": 1000, "seed_offset": 1_000_003},
        {"use_random_coordinates": False, "max_iterations": 1000, "seed_offset": 2_000_033},
        {"use_random_coordinates": True, "max_iterations": 2000, "seed_offset": 3_000_017},
    ]
    attempts = []
    cause_names = {int(value): name for name, value in rdDistGeom.EmbedFailureCauses.names.items()}
    for attempt_number, strategy in enumerate(strategies, start=1):
        mol = Chem.MolFromSmiles(row["canonical_smiles"])
        if mol is None:
            return None, {"status": "invalid_smiles", "attempts": attempts}
        params = AllChem.ETKDGv3()
        params.randomSeed = int((SEED + queue_index + strategy["seed_offset"]) % 2_000_000_000)
        params.maxIterations = strategy["max_iterations"]
        params.useRandomCoords = strategy["use_random_coordinates"]
        params.trackFailures = True
        started = time.time()
        conf_id = AllChem.EmbedMolecule(mol, params)
        failure_counts = {
            cause_names.get(index, str(index)): int(count)
            for index, count in enumerate(params.GetFailureCounts())
            if count
        }
        attempt = {
            "attempt": attempt_number,
            "seed": params.randomSeed,
            "max_iterations": params.maxIterations,
            "use_random_coordinates": params.useRandomCoords,
            "conformer_id": int(conf_id),
            "elapsed_seconds": round(time.time() - started, 3),
            "failure_causes": failure_counts,
        }
        attempts.append(attempt)
        if conf_id < 0:
            continue
        identity_ok = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True) == row["canonical_smiles"]
        attempt["isomeric_smiles_identity_check"] = identity_ok
        if not identity_ok:
            continue

        mmff_available = bool(AllChem.MMFFHasAllMoleculeParams(mol))
        if mmff_available:
            AllChem.MMFFOptimizeMolecule(mol, maxIters=200)
        mol.SetProp("_Name", row["molecule_chembl_id"])
        for key, value in row.items():
            mol.SetProp(key, str(value))
        return mol, {
            "status": "recovered",
            "successful_attempt": attempt_number,
            "mmff_optimized": mmff_available,
            "attempts": attempts,
        }
    return None, {"status": "unresolved_after_three_retries", "attempts": attempts}


def write_single_molecule(path: Path, mol: Chem.Mol) -> None:
    writer = Chem.SDWriter(str(path))
    writer.write(mol)
    writer.close()


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="qsar_ge7_full", help="GNINA preparation run containing embedding_failures")
    parser.add_argument("--retry-run-id", default=None, help="Output retry folder; defaults to the historical GNINA retry folder for qsar_ge7_full")
    parser.add_argument("--queue-path", type=Path, default=QUEUE, help="CSV.GZ queue used to map failed IDs to structures")
    args = parser.parse_args()
    run_dir = BASE / "output" / "dpp4_gnina_queue" / args.run_id
    retry_id = args.retry_run_id or ("qsar_ge7_full_retry" if args.run_id == "qsar_ge7_full" else f"{args.run_id}_retry")
    out_dir = BASE / "output" / "dpp4_gnina_queue" / retry_id
    queue_path = args.queue_path.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    recovered_dir = out_dir / "recovered_ligands"
    recovered_dir.mkdir(exist_ok=True)
    source = json.loads((run_dir / "preparation_manifest.json").read_text(encoding="utf-8"))
    failures = source["embedding_failures"]
    wanted = {item["molecule_chembl_id"] for item in failures}
    rows = load_queue_rows(wanted, queue_path)
    if set(rows) != wanted:
        raise RuntimeError(f"Could not map every failed ID to a queue row: {sorted(wanted-set(rows))[:5]}")

    progress_path = out_dir / "retry_progress.json"
    progress = json.loads(progress_path.read_text(encoding="utf-8")) if progress_path.exists() else {"records": {}}
    records = progress["records"]

    # Preserve any valid molecule from the earlier interrupted pilot file.
    old_sdf = out_dir / "recovered_retry_ligands.sdf"
    if old_sdf.exists():
        for mol in Chem.SDMolSupplier(str(old_sdf), removeHs=False, sanitize=False):
            if mol and mol.HasProp("molecule_chembl_id"):
                chembl_id = mol.GetProp("molecule_chembl_id")
                if chembl_id not in records and chembl_id in rows:
                    write_single_molecule(recovered_dir / f"{chembl_id}.sdf", mol)
                    records[chembl_id] = {
                        "status": "recovered_in_initial_retry_pilot",
                        "queue_index": next(item["queue_index"] for item in failures if item["molecule_chembl_id"] == chembl_id),
                        "canonical_smiles": rows[chembl_id]["canonical_smiles"],
                        "predicted_pchembl_dpp4_qsar": rows[chembl_id]["predicted_pchembl_dpp4_qsar"],
                        "successful_attempt": "pilot details unavailable",
                    }
        atomic_json(progress_path, progress)

    started = time.time()
    for position, item in enumerate(failures, start=1):
        chembl_id = item["molecule_chembl_id"]
        if chembl_id in records:
            continue
        row = rows[chembl_id]
        mol, result = try_embedding(row, item["queue_index"])
        record = {
            "queue_index": item["queue_index"],
            "molecule_chembl_id": chembl_id,
            "canonical_smiles": row["canonical_smiles"],
            "predicted_pchembl_dpp4_qsar": row["predicted_pchembl_dpp4_qsar"],
            **result,
        }
        records[chembl_id] = record
        if mol is not None:
            write_single_molecule(recovered_dir / f"{chembl_id}.sdf", mol)
        progress["status"] = "running"
        progress["processed_failures"] = len(records)
        progress["total_failures"] = len(failures)
        progress["updated_at_epoch"] = time.time()
        atomic_json(progress_path, progress)
        print(f"Retry {len(records)}/{len(failures)}: {chembl_id} -> {record['status']}", flush=True)

    ordered = [records[item["molecule_chembl_id"]] for item in failures]
    # The first molecule recovered by the interrupted pilot predates the
    # current checkpoint schema and has its ID only as the records dictionary
    # key. Normalize it before writing the final CSV/SDF summary.
    for item, record in zip(failures, ordered):
        record.setdefault("molecule_chembl_id", item["molecule_chembl_id"])
    recovered_ids = [
        record["molecule_chembl_id"] for record in ordered
        if record["status"].startswith("recovered")
    ]
    combined_sdf = out_dir / "recovered_retry_ligands.sdf"
    writer = Chem.SDWriter(str(combined_sdf))
    for chembl_id in recovered_ids:
        mol = next(
            (candidate for candidate in Chem.SDMolSupplier(str(recovered_dir / f"{chembl_id}.sdf"), removeHs=False, sanitize=False) if candidate),
            None,
        )
        if mol:
            writer.write(mol)
    writer.close()

    results_csv = out_dir / "retry_results.csv"
    with results_csv.open("w", encoding="utf-8", newline="") as handle:
        fields = ["queue_index", "molecule_chembl_id", "predicted_pchembl_dpp4_qsar", "canonical_smiles", "status", "successful_attempt", "attempts"]
        table = csv.DictWriter(handle, fieldnames=fields)
        table.writeheader()
        for record in ordered:
            table.writerow({
                key: json.dumps(record.get(key, ""), ensure_ascii=False) if key == "attempts" else record.get(key, "")
                for key in fields
            })

    summary = {
        "source_run_id": args.run_id,
        "source_queue": str(queue_path.relative_to(ROOT)) if queue_path.is_relative_to(ROOT) else str(queue_path),
        "retry_run_id": retry_id,
        "original_embedding_failures": len(failures),
        "retry_method": "Two new ETKDGv3 seeds at maxIterations=1000, followed by one random-coordinate ETKDGv3 attempt at maxIterations=2000; input graph and stereochemistry preserved.",
        "recovered": len(recovered_ids),
        "unresolved": len(failures) - len(recovered_ids),
        "unresolved_ids": [record["molecule_chembl_id"] for record in ordered if not record["status"].startswith("recovered")],
        "recorded_embedding_attempt_seconds": round(sum(
            attempt.get("elapsed_seconds", 0.0)
            for record in ordered
            for attempt in record.get("attempts", [])
        ), 2),
        "initial_pilot_recovery_timing_available": False,
        "recovered_sdf": str(combined_sdf.relative_to(ROOT)),
        "retry_results_csv": str(results_csv.relative_to(ROOT)),
        "retry_progress_json": str(progress_path.relative_to(ROOT)),
        "unresolved_are_technical_preparation_failures_not_inactive_compounds": True,
    }
    progress.update({"status": "completed", "summary": summary, "updated_at_epoch": time.time()})
    atomic_json(progress_path, progress)
    (out_dir / "retry_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
