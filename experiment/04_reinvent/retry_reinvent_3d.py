"""Retry failed REINVENT 3D embeddings without changing molecular graphs."""

from __future__ import annotations

import csv
import gzip
import json
import time
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdDistGeom

rdBase.DisableLog("rdApp.warning")
rdBase.DisableLog("rdApp.error")
ROOT = Path(__file__).resolve().parents[2]
RUN_DIR = ROOT / "experiment/04_reinvent/output/gnina"
QUEUE = ROOT / "experiment/04_reinvent/output/dpp4_reinvent_screening_queue.csv.gz"
BASE_SEED = 20261216


def main() -> None:
    manifest_path = RUN_DIR / "preparation_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    failures = manifest["embedding_failures"]
    if not failures:
        print("No failed 3D embeddings to retry.")
        return
    wanted = {row["molecule_id"] for row in failures}
    queue_rows = {}
    with gzip.open(QUEUE, "rt", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["molecule_id"] in wanted:
                queue_rows[row["molecule_id"]] = row
    if set(queue_rows) != wanted:
        raise RuntimeError(f"Could not map failed IDs: {sorted(wanted-set(queue_rows))}")

    strategies = [
        {"random_coords": False, "max_iterations": 1000, "seed_offset": 1_000_003},
        {"random_coords": False, "max_iterations": 1000, "seed_offset": 2_000_033},
        {"random_coords": True, "max_iterations": 2000, "seed_offset": 3_000_017},
    ]
    cause_names = {int(value): name for name, value in rdDistGeom.EmbedFailureCauses.names.items()}
    attempts = []
    recovered = []
    unresolved = []
    for failed in failures:
        molecule_id = failed["molecule_id"]
        queue_index = int(failed["queue_index"])
        row = queue_rows[molecule_id]
        molecule_attempts = []
        result = None
        for number, strategy in enumerate(strategies, 1):
            mol = Chem.MolFromSmiles(row["canonical_smiles"])
            if mol is None:
                break
            params = AllChem.ETKDGv3()
            params.randomSeed = (BASE_SEED + queue_index + strategy["seed_offset"]) % 2_000_000_000
            params.maxIterations = strategy["max_iterations"]
            params.useRandomCoords = strategy["random_coords"]
            params.trackFailures = True
            started = time.time()
            conformer_id = AllChem.EmbedMolecule(mol, params)
            failure_counts = {cause_names.get(i, str(i)): int(count)
                              for i, count in enumerate(params.GetFailureCounts()) if count}
            attempt = {"attempt": number, "seed": params.randomSeed,
                       "max_iterations": params.maxIterations,
                       "use_random_coordinates": params.useRandomCoords,
                       "conformer_id": int(conformer_id),
                       "elapsed_seconds": round(time.time() - started, 3),
                       "failure_causes": failure_counts}
            molecule_attempts.append(attempt)
            if conformer_id < 0:
                continue
            identity_ok = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True) == row["canonical_smiles"]
            attempt["isomeric_smiles_identity_check"] = identity_ok
            if not identity_ok:
                continue
            optimized = bool(AllChem.MMFFHasAllMoleculeParams(mol))
            if optimized:
                AllChem.MMFFOptimizeMolecule(mol, maxIters=200)
            mol.SetProp("_Name", molecule_id)
            for key, value in row.items():
                mol.SetProp(key, str(value))
            result = mol
            recovered.append(mol)
            break
        attempts.append({"molecule_id": molecule_id,
                         "status": "recovered" if result is not None else "unresolved_after_three_retries",
                         "attempts": molecule_attempts})
        if result is None:
            unresolved.append(failed)

    recovered_sdf = RUN_DIR / "ligands_retry_recovered.sdf"
    writer = Chem.SDWriter(str(recovered_sdf))
    for mol in recovered:
        writer.write(mol)
    writer.close()
    if recovered:
        manifest["chunks"].append({"file": recovered_sdf.name,
                                   "input_count": len(recovered),
                                   "prepared_count": len(recovered),
                                   "retry_recovered": True})
    manifest["embedding_failures"] = unresolved
    manifest["prepared_count"] += len(recovered)
    manifest["retry_summary"] = {"attempted": len(failures), "recovered": len(recovered),
                                 "unresolved": len(unresolved),
                                 "method": "3 ETKDGv3 retries with new deterministic seeds; one random-coordinate attempt; canonical isomeric SMILES identity required; MMFF optimization only when parameters exist."}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (RUN_DIR / "3d_retry_summary.json").write_text(json.dumps({"records": attempts,
        "attempted": len(failures), "recovered": len(recovered), "unresolved": len(unresolved)},
        indent=2), encoding="utf-8")
    print(json.dumps({"attempted": len(failures), "recovered": len(recovered),
                      "unresolved": len(unresolved), "sdf": recovered_sdf.name}, indent=2))


if __name__ == "__main__":
    main()
