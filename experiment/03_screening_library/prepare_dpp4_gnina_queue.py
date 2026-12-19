"""Generate reproducible 3D SDF chunks for the DPP-4 QSAR priority queue."""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import gzip
import itertools
import json
import time
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
QUEUE = BASE / "output" / "chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz"
SEED = 20261216


def prepare_one(args: tuple[int, dict[str, str]]) -> tuple[int, str, bytes | None, bool]:
    index, row = args
    molecule_id = row.get("molecule_id", row.get("molecule_chembl_id", ""))
    mol = Chem.MolFromSmiles(row["canonical_smiles"])
    if mol is None:
        return index, molecule_id, None, False
    mol.SetProp("_Name", molecule_id)
    mol.SetProp("molecule_id", molecule_id)
    for key, value in row.items():
        if value is not None:
            mol.SetProp(key, str(value))
    params = AllChem.ETKDGv3()
    params.randomSeed = SEED + index
    params.maxIterations = 1000
    if AllChem.EmbedMolecule(mol, params) < 0:
        return index, molecule_id, None, False
    mmff = bool(AllChem.MMFFHasAllMoleculeParams(mol))
    if mmff:
        AllChem.MMFFOptimizeMolecule(mol, maxIters=200)
    return index, molecule_id, mol.ToBinary(Chem.PropertyPickleOptions.AllProps), mmff


def write_manifest(path: Path, manifest: dict) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    temp.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="qsar_ge7_pilot")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--chunk-size", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--queue-path", type=Path, default=QUEUE, help="Optional CSV/CSV.GZ queue; defaults to the pChEMBL >= 7 queue")
    parser.add_argument("--output-dir", type=Path, default=None, help="Optional output directory for prepared SDF chunks")
    args = parser.parse_args()
    queue_path = args.queue_path.resolve()
    if queue_path == QUEUE.resolve():
        queue_summary = json.loads((BASE / "output" / "chembl37_dpp4_qsar_priority_queue_summary.json").read_text(encoding="utf-8"))
        queue_size = queue_summary["selected_for_next_stage"]
    else:
        import pandas as pd
        queue_frame = pd.read_csv(queue_path, nrows=0)
        id_column = "molecule_id" if "molecule_id" in queue_frame.columns else "molecule_chembl_id"
        queue_size = len(pd.read_csv(queue_path, usecols=[id_column]))
    effective_limit = min(args.limit, queue_size) if args.limit > 0 else queue_size
    out_dir = (args.output_dir or BASE / "output" / "dpp4_gnina_queue" / args.run_id).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "preparation_manifest.json"
    start_time = time.time()
    manifest = {
        "source_queue": str(queue_path.relative_to(ROOT)) if queue_path.is_relative_to(ROOT) else str(queue_path),
        "run_id": args.run_id,
        "seed": SEED,
        "requested_limit": effective_limit,
        "chunk_size": args.chunk_size,
        "workers": args.workers,
        "method": "RDKit ETKDGv3, maxIterations=1000; MMFF optimization up to 200 iterations when parameters are available",
        "chunks": [],
        "embedding_failures": [],
        "mmff_optimized_count": 0,
        "mmff_parameters_unavailable_count": 0,
        "prepared_count": 0,
        "status": "running",
    }

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool, gzip.open(
        queue_path, "rt", encoding="utf-8", newline=""
    ) as handle:
        rows = iter(csv.DictReader(handle))
        offset = 0
        while offset < effective_limit:
            chunk_rows = list(itertools.islice(rows, args.chunk_size))
            if not chunk_rows:
                break
            indexed_rows = [(offset + i, row) for i, row in enumerate(chunk_rows)]
            chunk_number = len(manifest["chunks"]) + 1
            chunk_file = out_dir / f"ligands_{chunk_number:05d}.sdf"
            prepared_chunk = 0
            results = list(pool.map(prepare_one, indexed_rows, chunksize=10))
            writer = Chem.SDWriter(str(chunk_file))
            for mol_index, chembl_id, binary, mmff in results:
                if binary is None:
                    manifest["embedding_failures"].append({"queue_index": mol_index, "molecule_id": chembl_id})
                    continue
                writer.write(Chem.Mol(binary))
                prepared_chunk += 1
                manifest["mmff_optimized_count"] += int(mmff)
                manifest["mmff_parameters_unavailable_count"] += int(not mmff)
            writer.close()
            manifest["chunks"].append({
                "file": chunk_file.name,
                "input_count": len(chunk_rows),
                "prepared_count": prepared_chunk,
            })
            manifest["prepared_count"] += prepared_chunk
            manifest["elapsed_seconds"] = round(time.time() - start_time, 2)
            write_manifest(manifest_path, manifest)
            print(f"Prepared {manifest['prepared_count']:,}/{effective_limit:,}; failures={len(manifest['embedding_failures']):,}", flush=True)
            offset += len(chunk_rows)

    manifest["status"] = "completed"
    manifest["elapsed_seconds"] = round(time.time() - start_time, 2)
    write_manifest(manifest_path, manifest)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
