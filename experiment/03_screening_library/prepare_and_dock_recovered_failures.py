"""Wait for 3D retry results, create a supplemental queue, and GNINA-score recovered ligands."""

from __future__ import annotations

import json
import argparse
import subprocess
import sys
import time
from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
rdBase.DisableLog("rdApp.error")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
CHUNK_SIZE = 10


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--retry-run-id", default="qsar_ge7_full_retry")
    parser.add_argument("--run-id", default="qsar_ge7_recovered")
    args = parser.parse_args()
    retry_dir = BASE / "output" / "dpp4_gnina_queue" / args.retry_run_id
    run_dir = BASE / "output" / "dpp4_gnina_queue" / args.run_id
    summary_path = retry_dir / "retry_summary.json"
    sdf_path = retry_dir / "recovered_retry_ligands.sdf"
    print("Waiting for the checkpointed 3D retry process to finish.", flush=True)
    while not summary_path.exists():
        time.sleep(30)

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    recovered = summary["recovered"]
    if recovered <= 0:
        print("No structures were recovered; there is no supplemental GNINA queue.", flush=True)
        return

    run_dir.mkdir(parents=True, exist_ok=True)
    molecules = [mol for mol in Chem.SDMolSupplier(str(sdf_path), removeHs=False, sanitize=False) if mol]
    if len(molecules) != recovered:
        raise RuntimeError(f"Retry summary says {recovered} recovered molecules but SDF contains {len(molecules)}")

    chunks = []
    for start in range(0, len(molecules), CHUNK_SIZE):
        chunk_number = start // CHUNK_SIZE + 1
        chunk_name = f"ligands_{chunk_number:05d}.sdf"
        writer = Chem.SDWriter(str(run_dir / chunk_name))
        part = molecules[start : start + CHUNK_SIZE]
        for mol in part:
            if not mol.HasProp("molecule_chembl_id") or not mol.HasProp("canonical_smiles"):
                raise RuntimeError("A recovered molecule is missing its ChEMBL ID or canonical SMILES")
            writer.write(mol)
        writer.close()
        chunks.append({"file": chunk_name, "input_count": len(part), "prepared_count": len(part)})

    manifest = {
        "source_retry_summary": str(summary_path.relative_to(ROOT)),
        "run_id": args.run_id,
        "requested_limit": recovered,
        "prepared_count": recovered,
        "seed": 20261216,
        "method": "Structure-preserving ETKDGv3 retry results; see the source retry CSV for seeds, attempts, and identity checks.",
        "chunks": chunks,
        "embedding_failures": [],
        "status": "completed",
    }
    (run_dir / "preparation_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    command = [
        sys.executable, "experiment/03_screening_library/run_dpp4_gnina_queue.py",
        "--run-id", args.run_id, "--workers", "2", "--cpu-per-worker", "2",
    ]
    with (run_dir / "controller_stdout.log").open("w", encoding="utf-8") as stdout, (run_dir / "controller_stderr.log").open("w", encoding="utf-8") as stderr:
        result = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Supplemental GNINA run exited with code {result.returncode}")

    command = [sys.executable, "experiment/03_screening_library/summarize_dpp4_gnina_queue.py", "--run-id", args.run_id]
    with (run_dir / "summary_stdout.log").open("w", encoding="utf-8") as stdout, (run_dir / "summary_stderr.log").open("w", encoding="utf-8") as stderr:
        result = subprocess.run(command, cwd=ROOT, stdout=stdout, stderr=stderr, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Supplemental GNINA summary exited with code {result.returncode}")
    print(f"Supplemental GNINA scores saved for {recovered} recovered compounds in {args.run_id}.", flush=True)


if __name__ == "__main__":
    main()
