"""Canonicalize, check novelty, and prioritize REINVENT-generated DPP-4 structures."""

from __future__ import annotations

import csv
import hashlib
import os
import gzip
import json
from collections import Counter
from pathlib import Path

import numpy as np
from rdkit import Chem, rdBase, DataStructs
from rdkit.Chem import Crippen, Descriptors, Lipinski, QED, rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.ensemble import RandomForestRegressor

rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
HERE = ROOT / "experiment" / "04_reinvent"
OUT = HERE / "output"
RAW_FILES = {
    "de_novo": OUT / "reinvent_pubchem_raw.csv",
    "mol2mol": OUT / "mol2mol_raw.csv",
}
CATALOG = BASE / "output" / "chembl37_full_catalog_prefiltered_candidates.csv.gz"
ACTIVITY = BASE / "input" / "chembl37_dpp4_ic50_compound_medians.csv"
SEED_FILE = HERE / "input" / "dpp4_seed_molecules.smi"
SEED = 20261216
REINVENT_HOME = Path(os.environ.get(
    "REINVENT4_HOME", "C:/Users/DS/deep-learning/repos/MolecularAI/REINVENT4"
))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def open_text(path: Path):
    return gzip.open(path, "rt", encoding="utf-8", newline="") if path.suffix == ".gz" else path.open(
        encoding="utf-8", newline=""
    )


def write_rows(path: Path, rows: list[dict], fields: list[str]) -> None:
    handle = gzip.open(path, "wt", encoding="utf-8", newline="") if path.suffix == ".gz" else path.open(
        "w", encoding="utf-8", newline=""
    )
    with handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    generated: dict[str, dict] = {}
    raw_count = Counter()
    invalid_rows = []
    for method, path in RAW_FILES.items():
        for row_index, row in enumerate(read_csv(path), start=1):
            raw_count[method] += 1
            smiles = row.get("SMILES", "").strip()
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                invalid_rows.append({"method": method, "row": row_index, "smiles": smiles})
                continue
            canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
            if canonical not in generated:
                generated[canonical] = {
                    "canonical_smiles": canonical,
                    "generation_methods": set(),
                    "source_seeds": set(),
                    "nll_values": [],
                    "generator_tanimoto_values": [],
                }
            item = generated[canonical]
            item["generation_methods"].add(method)
            if row.get("Input_SMILES"):
                item["source_seeds"].add(row["Input_SMILES"])
            if row.get("NLL"):
                item["nll_values"].append(float(row["NLL"]))
            if row.get("Tanimoto"):
                item["generator_tanimoto_values"].append(float(row["Tanimoto"]))

    seed_smiles = {Chem.MolToSmiles(Chem.MolFromSmiles(line.split("\t")[0]), canonical=True, isomericSmiles=True)
                   for line in SEED_FILE.read_text(encoding="utf-8").splitlines() if line.strip()}
    catalog_smiles: set[str] = set()
    catalog_scaffolds: set[str] = set()
    with open_text(CATALOG) as handle:
        for row in csv.DictReader(handle):
            if row.get("canonical_smiles"):
                library_smiles = row["canonical_smiles"]
                catalog_smiles.add(library_smiles)
                library_mol = Chem.MolFromSmiles(library_smiles)
                if library_mol is not None:
                    library_scaffold = Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(library_mol))
                    if library_scaffold:
                        catalog_scaffolds.add(library_scaffold)
    activity_rows = read_csv(ACTIVITY)
    activity_smiles = {row["canonical_smiles"] for row in activity_rows if row.get("canonical_smiles")}

    train_mols = [Chem.MolFromSmiles(row["canonical_smiles"]) for row in activity_rows]
    fpgen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    train_fps = [fpgen.GetFingerprint(mol) for mol in train_mols if mol is not None]
    train_ids = [row["molecule_chembl_id"] for row, mol in zip(activity_rows, train_mols) if mol is not None]
    train_y = np.asarray([float(row["median_pchembl_value"]) for row, mol in zip(activity_rows, train_mols)
                          if mol is not None], dtype=np.float32)
    train_x = np.asarray([fpgen.GetFingerprintAsNumPy(mol) for mol in train_mols if mol is not None], dtype=np.uint8)
    qsar = RandomForestRegressor(n_estimators=500, min_samples_leaf=2, max_features=0.5,
                                 n_jobs=1, random_state=SEED)
    qsar.fit(train_x, train_y)

    rows = []
    druglike_rows = []
    generated_mols = [Chem.MolFromSmiles(smiles) for smiles in generated]
    generated_fp_arrays = np.asarray([fpgen.GetFingerprintAsNumPy(mol) for mol in generated_mols], dtype=np.uint8)
    generated_predictions = qsar.predict(generated_fp_arrays)
    for index, ((smiles, item), mol, predicted_activity) in enumerate(
        zip(generated.items(), generated_mols, generated_predictions), start=1
    ):
        fp = fpgen.GetFingerprint(mol)
        sims = DataStructs.BulkTanimotoSimilarity(fp, train_fps)
        nearest_idx = int(np.argmax(sims)) if sims else -1
        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)
        hbd = Lipinski.NumHDonors(mol)
        hba = Lipinski.NumHAcceptors(mol)
        ro5_violations = sum((mw > 500, logp > 5, hbd > 5, hba > 10))
        passes = 200 <= mw <= 500 and -1 <= logp <= 5 and ro5_violations == 0
        exact_screened = smiles in catalog_smiles
        exact_activity = smiles in activity_smiles
        exact_seed = smiles in seed_smiles
        murcko = Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol))
        record = {
            "molecule_id": f"RNV{index:06d}",
            "canonical_smiles": smiles,
            "generation_methods": ";".join(sorted(item["generation_methods"])),
            "source_seeds": ";".join(sorted(item["source_seeds"])),
            "REINVENT_NLL_min": min(item["nll_values"]) if item["nll_values"] else "",
            "Mol2Mol_reported_Tanimoto_max": max(item["generator_tanimoto_values"])
            if item["generator_tanimoto_values"] else "",
            "MW": round(mw, 3), "logP": round(logp, 3),
            "TPSA": round(Descriptors.TPSA(mol), 3), "HBD": hbd, "HBA": hba,
            "rotatable_bonds": Lipinski.NumRotatableBonds(mol),
            "QED": round(QED.qed(mol), 4),
            "Lipinski_violations": ro5_violations,
            "QSAR_predicted_pChEMBL": round(float(predicted_activity), 4),
            "max_training_Tanimoto": round(float(sims[nearest_idx]), 4) if nearest_idx >= 0 else "",
            "nearest_training_id": train_ids[nearest_idx] if nearest_idx >= 0 else "",
            "Murcko_scaffold": murcko,
            "Murcko_scaffold_in_screened_ChEMBL_pool": (murcko in catalog_scaffolds) if murcko else "",
            "novel_Murcko_scaffold_vs_screened_ChEMBL_pool": bool(murcko and murcko not in catalog_scaffolds),
            "exact_match_screened_ChEMBL_pool": exact_screened,
            "exact_match_DPP4_activity_training": exact_activity,
            "exact_match_seed": exact_seed,
            "passes_same_druglike_prefilter": passes,
            "novel_vs_available_exact_sets": not (exact_screened or exact_activity or exact_seed),
        }
        rows.append(record)
        if record["passes_same_druglike_prefilter"] and record["novel_vs_available_exact_sets"]:
            druglike_rows.append(record)

    fields = list(rows[0]) if rows else []
    write_rows(OUT / "dpp4_reinvent_generated_scored.csv", rows, fields)
    queue_fields = ["molecule_id", "canonical_smiles", "generation_methods", "source_seeds",
                    "REINVENT_NLL_min", "Mol2Mol_reported_Tanimoto_max", "MW", "logP", "TPSA",
                    "HBD", "HBA", "rotatable_bonds", "QED", "Lipinski_violations",
                    "QSAR_predicted_pChEMBL", "max_training_Tanimoto", "nearest_training_id"]
    write_rows(OUT / "dpp4_reinvent_screening_queue.csv.gz", druglike_rows, queue_fields)
    method_counts = Counter(method for row in rows for method in row["generation_methods"].split(";"))
    summary = {
        "reinvent_version": "4.8.24",
        "reinvent_repository_commit": "98816bf",
        "generation_seeds": {"de_novo": 20261220, "mol2mol": 20261221},
        "prior_files": {
            name: {"file": filename, "sha256": hashlib.sha256((REINVENT_HOME / "priors" / filename).read_bytes()).hexdigest()}
            for name, filename in (("de_novo", "reinvent_pubchem.prior"),
                                   ("mol2mol", "mol2mol_medium_similarity.prior"))
            if (REINVENT_HOME / "priors" / filename).exists()
        },
        "raw_generated_rows_by_method": dict(raw_count),
        "raw_generated_rows_total": sum(raw_count.values()),
        "invalid_raw_smiles": len(invalid_rows),
        "unique_valid_structures": len(rows),
        "method_contributions_to_unique_structures": dict(method_counts),
        "exact_duplicates_of_seed_set": sum(bool(row["exact_match_seed"]) for row in rows),
        "exact_duplicates_of_prefiltered_chembl_pool": sum(bool(row["exact_match_screened_ChEMBL_pool"]) for row in rows),
        "exact_duplicates_of_dpp4_activity_training_set": sum(bool(row["exact_match_DPP4_activity_training"]) for row in rows),
        "passes_prefiltered_pool_mw_logp_lipinski_rules": sum(bool(row["passes_same_druglike_prefilter"]) for row in rows),
        "novel_exact_structures_passing_same_rules": len(druglike_rows),
        "novel_exact_structures_predicted_pchembl_ge7": sum(float(row["QSAR_predicted_pChEMBL"]) >= 7 for row in druglike_rows),
        "novel_exact_structures_with_training_similarity_ge0_85": sum(float(row["max_training_Tanimoto"]) >= 0.85 for row in druglike_rows),
        "unique_novel_Murcko_scaffolds_vs_screened_ChEMBL_pool": len({row["Murcko_scaffold"] for row in druglike_rows
                                                                          if row["Murcko_scaffold"] and row["novel_Murcko_scaffold_vs_screened_ChEMBL_pool"]}),
        "acyclic_generated_structures_passing_filters": sum(not bool(row["Murcko_scaffold"]) for row in druglike_rows),
        "novelty_definition": "Not an exact canonical-SMILES match to the project's screened ChEMBL pool, DPP-4 activity training structures, or seed set; not a claim of global novelty or patentability.",
        "druglike_prefilter": "MW 200-500 Da, RDKit Crippen logP -1 to 5, zero Lipinski violations, matching the project's ChEMBL prefilter.",
        "QSAR_model": "Refit the project model: Morgan radius 2, 2048 bits; RandomForestRegressor 500 trees, min_samples_leaf 2, max_features 0.5, random_state 20261216.",
        "interpretation": "QSAR estimates on generated structures may be out-of-domain. Similarity is descriptive; no similarity cutoff was used to call compounds inactive or active.",
        "invalid_smiles_examples": invalid_rows[:100],
    }
    (OUT / "dpp4_reinvent_generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    queue = OUT / "dpp4_reinvent_screening_queue.csv.gz"
    print(json.dumps(summary, indent=2))
    print(f"screening_queue={queue} rows={len(druglike_rows)}")


if __name__ == "__main__":
    main()
