"""Select a deterministic, structurally diverse positive-control pilot set."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from rdkit import Chem, DataStructs
from rdkit.Chem import AllChem, Descriptors, rdFingerprintGenerator
from rdkit.SimDivFilters import rdSimDivPickers


ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "experiment" / "02_chembl_pilot" / "input" / "chembl_dpp4_ic50_pchembl_ge7.json"
OUT = ROOT / "experiment" / "02_chembl_pilot" / "input"
PILOT_SIZE = 24
SEED = 20261214

# Exclude boron-containing reversible covalent inhibitors and common strongly
# reactive electrophiles: this pilot is for the ordinary non-covalent GNINA path.
EXCLUDED_SMARTS = [
    "[B]",
    "[CX3H1](=O)[#6]",  # aldehydes
    "[CX3](=O)[Cl,Br,I]",  # acyl halides
    "[C;R]1[O;R][C;R]1",  # epoxides
    "[C]=[C]-[C](=O)",  # alpha,beta-unsaturated carbonyls
    "[C]#[N]",  # nitrile warheads, including reversible covalent DPP-4 inhibitors
]


def eligible(row: dict) -> tuple[Chem.Mol | None, str | None]:
    if row.get("target_chembl_id") != "CHEMBL284" or row.get("target_organism") != "Homo sapiens":
        return None, "target_mismatch"
    if (row.get("standard_type"), row.get("standard_units"), row.get("standard_relation")) != ("IC50", "nM", "="):
        return None, "not_exact_nanomolar_IC50"
    if row.get("standard_flag") != 1 or row.get("potential_duplicate") != 0:
        return None, "not_standard_or_duplicate"
    if row.get("data_validity_comment"):
        return None, "ChEMBL_data_validity_comment"
    try:
        if float(row.get("pchembl_value") or 0) < 7:
            return None, "pChEMBL_below_7"
    except ValueError:
        return None, "missing_pChEMBL"
    smiles = row.get("canonical_smiles")
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if mol is None:
        return None, "invalid_or_missing_SMILES"
    for smarts in EXCLUDED_SMARTS:
        query = Chem.MolFromSmarts(smarts)
        if mol.HasSubstructMatch(query):
            return None, "excluded_reactive_or_covalent_warhead"
    return mol, None


def main() -> None:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    rows_by_smiles: dict[str, tuple[dict, Chem.Mol]] = {}
    exclusions: dict[str, int] = {}
    for row in data["activities"]:
        mol, reason = eligible(row)
        if reason:
            exclusions[reason] = exclusions.get(reason, 0) + 1
            continue
        smiles = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        prior = rows_by_smiles.get(smiles)
        if prior is None or float(row["pchembl_value"]) > float(prior[0]["pchembl_value"]):
            rows_by_smiles[smiles] = (row, mol)

    candidates = sorted(rows_by_smiles.values(), key=lambda item: item[0]["molecule_chembl_id"])
    if len(candidates) < PILOT_SIZE:
        raise RuntimeError(f"Only {len(candidates)} eligible unique molecules; need {PILOT_SIZE}.")

    fpgen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    fingerprints = [fpgen.GetFingerprint(mol) for _, mol in candidates]

    def distance(i: int, j: int) -> float:
        return 1.0 - DataStructs.TanimotoSimilarity(fingerprints[i], fingerprints[j])

    picker = rdSimDivPickers.MaxMinPicker()
    selected_idx = list(picker.LazyPick(distance, len(candidates), PILOT_SIZE, seed=SEED))
    selected = [candidates[i] for i in selected_idx]

    sdf_path = OUT / "dpp4_positive_control_pilot_24.sdf"
    csv_path = OUT / "dpp4_positive_control_pilot_24.csv"
    writer = Chem.SDWriter(str(sdf_path))
    csv_rows = []
    embed_failures = []
    for idx, (row, mol) in enumerate(selected):
        mol3d = Chem.AddHs(mol)
        status = AllChem.EmbedMolecule(mol3d, randomSeed=SEED + idx)
        if status != 0:
            embed_failures.append(row["molecule_chembl_id"])
            continue
        if AllChem.MMFFHasAllMoleculeParams(mol3d):
            AllChem.MMFFOptimizeMolecule(mol3d, maxIters=300)
        mol3d.SetProp("_Name", row["molecule_chembl_id"])
        mol3d.SetProp("ChEMBL_ID", row["molecule_chembl_id"])
        mol3d.SetProp("source_target", "CHEMBL284")
        mol3d.SetProp("source_activity_type", "IC50")
        mol3d.SetProp("source_activity_value_nM", str(row["standard_value"]))
        mol3d.SetProp("source_pChEMBL", str(row["pchembl_value"]))
        mol3d.SetProp("source_assay_id", row["assay_chembl_id"])
        mol3d.SetProp("source_document_id", row.get("document_chembl_id") or "")
        mol3d.SetProp("pilot_role", "positive_control_for_runtime_and_input_pipeline_only")
        writer.write(mol3d)
        csv_rows.append(
            {
                "molecule_chembl_id": row["molecule_chembl_id"],
                "canonical_isomeric_smiles": Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True),
                "reported_IC50_nM": row["standard_value"],
                "reported_pChEMBL": row["pchembl_value"],
                "assay_chembl_id": row["assay_chembl_id"],
                "document_chembl_id": row.get("document_chembl_id") or "",
                "heavy_atoms": mol.GetNumHeavyAtoms(),
                "molecular_weight": round(Descriptors.MolWt(mol), 3),
            }
        )
    writer.close()
    if embed_failures:
        raise RuntimeError(f"3D embedding failed for selected molecules: {embed_failures}")

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer_csv = csv.DictWriter(handle, fieldnames=list(csv_rows[0]))
        writer_csv.writeheader()
        writer_csv.writerows(csv_rows)

    manifest = {
        "chembl_db_version": data.get("chembl_db_version"),
        "chembl_release_date": data.get("chembl_release_date"),
        "source_target": "CHEMBL284 / human DPP4",
        "raw_activity_rows": len(data["activities"]),
        "unique_canonical_structures_eligible": len(candidates),
        "selected_count": len(csv_rows),
        "selection": f"MaxMin diversity on Morgan radius 2 / 2048-bit fingerprints; fixed seed {SEED}",
        "inclusion": "exact human DPP4 IC50, nM, pChEMBL >= 7, standard_flag=1, potential_duplicate=0, no ChEMBL validity comment, parseable isomeric SMILES",
        "exclusions": "B-containing compounds, nitriles, aldehydes, acyl halides, epoxides, and alpha,beta-unsaturated carbonyls excluded from this non-covalent pilot",
        "role_and_limit": "Positive-control compounds are used only to check input handling and throughput; they are not novel screening hits or an unbiased chemical-space sample.",
        "embed": f"RDKit ETKDG with seed {SEED}+record index; MMFF optimization when parameters are available",
        "exclusion_counts": exclusions,
        "files": [str(sdf_path.relative_to(ROOT)), str(csv_path.relative_to(ROOT))],
    }
    (OUT / "pilot_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
