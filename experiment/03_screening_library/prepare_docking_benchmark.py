"""Prepare a seeded 100-compound benchmark sample from the full filtered pool."""

from __future__ import annotations

import csv
import gzip
import json
import random
import time
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
POOL = BASE / "output" / "chembl37_full_catalog_prefiltered_candidates.csv.gz"
OUT = BASE / "output"
SEED = 20261216
SAMPLE_SIZE = 100


def reservoir_sample() -> list[dict[str, str]]:
    rng = random.Random(SEED)
    sample: list[dict[str, str]] = []
    with gzip.open(POOL, "rt", encoding="utf-8", newline="") as handle:
        for index, row in enumerate(csv.DictReader(handle), start=1):
            if index <= SAMPLE_SIZE:
                sample.append(row)
            else:
                replacement = rng.randrange(index)
                if replacement < SAMPLE_SIZE:
                    sample[replacement] = row
    return sample


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.time()
    rows = reservoir_sample()
    sdf_path = OUT / "full_catalog_docking_benchmark_100.sdf"
    csv_path = OUT / "full_catalog_docking_benchmark_100.csv"
    writer = Chem.SDWriter(str(sdf_path))
    prepared = []
    failures = []
    mmff_optimized = 0
    mmff_unavailable = []
    for row in rows:
        mol = Chem.MolFromSmiles(row["canonical_smiles"])
        if mol is None:
            failures.append(row["molecule_chembl_id"])
            continue
        mol.SetProp("_Name", row["molecule_chembl_id"])
        for key, value in row.items():
            if value is not None:
                mol.SetProp(key, str(value))
        params = AllChem.ETKDGv3()
        params.randomSeed = SEED + len(prepared)
        params.maxIterations = 1000
        if AllChem.EmbedMolecule(mol, params) < 0:
            failures.append(row["molecule_chembl_id"])
            continue
        if AllChem.MMFFHasAllMoleculeParams(mol):
            AllChem.MMFFOptimizeMolecule(mol, maxIters=200)
            mmff_optimized += 1
        else:
            mmff_unavailable.append(row["molecule_chembl_id"])
        writer.write(mol)
        prepared.append(row)
    writer.close()
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        fields = list(rows[0]) if rows else []
        csv_writer = csv.DictWriter(handle, fieldnames=fields)
        csv_writer.writeheader()
        csv_writer.writerows(prepared)
    manifest = {
        "source": str(POOL.relative_to(ROOT)),
        "seed": SEED,
        "requested_sample_size": SAMPLE_SIZE,
        "prepared_count": len(prepared),
        "embedding_failures": failures,
        "MMFF_optimized": mmff_optimized,
        "MMFF_parameters_unavailable": mmff_unavailable,
        "method": "reservoir sampling over the full filtered candidate file, followed by RDKit ETKDGv3 and MMFF optimization when parameters are available",
        "elapsed_seconds": round(time.time() - started, 2),
        "sdf": str(sdf_path.relative_to(ROOT)),
        "csv": str(csv_path.relative_to(ROOT)),
    }
    (OUT / "docking_benchmark_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
