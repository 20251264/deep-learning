"""Filter the random ChEMBL pool and select a diverse screening set."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import AllChem, Descriptors, rdFingerprintGenerator
from rdkit.SimDivFilters import rdSimDivPickers


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
INPUT = BASE / "input"
OUTPUT = BASE / "output"
POOL_CSV = INPUT / "chembl37_random_druglike_pool.csv"
ACTIVE_JSON = INPUT / "chembl37_dpp4_pchembl_ge6_activities.json"
PILOT_CSV = ROOT / "experiment" / "02_chembl_pilot" / "input" / "dpp4_positive_control_pilot_24.csv"
PILOT_SIZE = 1000
SEED = 20261215
ALLOWED_ELEMENTS = {"C", "N", "O", "S", "P", "F", "Cl", "Br", "I"}

WARHEAD_SMARTS = [
    "[B]",  # boron-containing reversible covalent warheads
    "[CX3H1](=O)[#6]",  # aldehydes
    "[CX3](=O)[Cl,Br,I]",  # acyl halides
    "[C;R]1[O;R][C;R]1",  # epoxides
    "[C]=[C]-[C](=O)",  # alpha,beta-unsaturated carbonyls
    "[C]#[N]",  # nitrile warheads (conservative project exclusion)
]


def load_known_active_ids() -> set[str]:
    data = json.loads(ACTIVE_JSON.read_text(encoding="utf-8"))
    if len(data["activities"]) != data["retrieved_activity_rows"]:
        raise ValueError("The saved DPP-4 activity snapshot is incomplete.")
    return {
        row["molecule_chembl_id"]
        for row in data["activities"]
        if row.get("molecule_chembl_id") and float(row.get("pchembl_value") or 0) >= 6
    }


def build_queries() -> list[Chem.Mol]:
    return [Chem.MolFromSmarts(smarts) for smarts in WARHEAD_SMARTS]


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    known_active_ids = load_known_active_ids()
    with PILOT_CSV.open(encoding="utf-8", newline="") as handle:
        positive_control_ids = {row["molecule_chembl_id"] for row in csv.DictReader(handle)}
    known_active_ids |= positive_control_ids
    warhead_queries = build_queries()

    with POOL_CSV.open(encoding="utf-8", newline="") as handle:
        pool_rows = list(csv.DictReader(handle))

    exclusions: Counter[str] = Counter()
    candidates: dict[str, tuple[dict, Chem.Mol]] = {}
    seen_ids: set[str] = set()
    for row in pool_rows:
        chembl_id = row.get("molecule_chembl_id") or ""
        if not chembl_id:
            exclusions["missing_chembl_id"] += 1
            continue
        if chembl_id in seen_ids:
            exclusions["duplicate_chembl_id"] += 1
            continue
        seen_ids.add(chembl_id)
        if chembl_id in known_active_ids:
            exclusions["known_potent_DPP4_or_positive_control"] += 1
            continue
        if row.get("molecule_type") != "Small molecule":
            exclusions["not_small_molecule"] += 1
            continue
        # ChEMBL uses -1 for unspecified/not-classified in this field; atom
        # content and molecule_type are checked separately below.
        if row.get("inorganic_flag") not in {"0", "-1", "False", "false", "None", ""}:
            exclusions["inorganic"] += 1
            continue
        if row.get("biotherapeutic") not in {"None", "", "null"}:
            exclusions["biotherapeutic"] += 1
            continue
        smiles = row.get("canonical_smiles") or ""
        mol = Chem.MolFromSmiles(smiles) if smiles else None
        if mol is None:
            exclusions["missing_or_invalid_structure"] += 1
            continue
        if len(Chem.GetMolFrags(mol)) != 1:
            exclusions["multicomponent_or_salt"] += 1
            continue
        heavy_atoms = mol.GetNumHeavyAtoms()
        if not 15 <= heavy_atoms <= 50:
            exclusions["heavy_atom_count_outside_15_50"] += 1
            continue
        charge = sum(atom.GetFormalCharge() for atom in mol.GetAtoms())
        if not -1 <= charge <= 1:
            exclusions["net_formal_charge_outside_minus1_plus1"] += 1
            continue
        elements = {atom.GetSymbol() for atom in mol.GetAtoms()}
        if not elements <= ALLOWED_ELEMENTS:
            exclusions["element_outside_CHNOPS_FClBrI"] += 1
            continue
        matched = next((i for i, query in enumerate(warhead_queries) if mol.HasSubstructMatch(query)), None)
        if matched is not None:
            exclusions[f"project_reactive_motif_rule_{matched + 1}"] += 1
            continue
        canonical = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        if canonical in candidates:
            exclusions["duplicate_canonical_structure"] += 1
            continue
        row["canonical_smiles"] = canonical
        candidates[canonical] = (row, mol)

    if len(candidates) < PILOT_SIZE:
        raise RuntimeError(
            f"Only {len(candidates)} unique eligible structures remain; fetch more random pages before selection."
        )

    candidate_items = list(candidates.items())
    fingerprint_generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    fingerprints = [fingerprint_generator.GetFingerprint(mol) for _, (_, mol) in candidate_items]
    picker = rdSimDivPickers.MaxMinPicker()
    picked = list(picker.LazyBitVectorPick(fingerprints, len(fingerprints), min(len(fingerprints), PILOT_SIZE + 100), seed=SEED))

    sdf_path = OUTPUT / "chembl37_dpp4_screening_library_1000.sdf"
    csv_path = OUTPUT / "chembl37_dpp4_screening_library_1000.csv"
    sdf_writer = Chem.SDWriter(str(sdf_path))
    table_rows = []
    embed_failures = []
    mmff_optimized = []
    mmff_unavailable = []
    for selection_rank, candidate_index in enumerate(picked, start=1):
        if len(table_rows) >= PILOT_SIZE:
            break
        canonical, (row, source_mol) = candidate_items[candidate_index]
        mol = Chem.AddHs(Chem.Mol(source_mol))
        params = AllChem.ETKDGv3()
        params.randomSeed = SEED + selection_rank
        params.maxIterations = 30
        conformer_id = AllChem.EmbedMolecule(mol, params)
        if conformer_id < 0:
            embed_failures.append(row["molecule_chembl_id"])
            continue
        if AllChem.MMFFHasAllMoleculeParams(mol):
            AllChem.MMFFOptimizeMolecule(mol, maxIters=200)
            mmff_optimized.append(row["molecule_chembl_id"])
        else:
            mmff_unavailable.append(row["molecule_chembl_id"])

        mol.SetProp("_Name", row["molecule_chembl_id"])
        mol.SetProp("molecule_chembl_id", row["molecule_chembl_id"])
        mol.SetProp("canonical_isomeric_smiles", canonical)
        mol.SetProp("screening_selection_rank", str(selection_rank))
        mol.SetProp("screening_role", "diverse_ChEMBL_screening_sample_not_known_DPP4_pchembl_ge6")
        mol.SetProp("target_activity_interpretation", "No standard nonduplicate DPP4 record with pChEMBL >= 6 in saved ChEMBL snapshot; not evidence of inactivity")
        mol.SetProp("MMFF_optimization", "applied" if row["molecule_chembl_id"] in mmff_optimized else "parameters unavailable")
        sdf_writer.write(mol)
        table_rows.append(
            {
                "selection_rank": selection_rank,
                "screening_library_rank": len(table_rows) + 1,
                "molecule_chembl_id": row["molecule_chembl_id"],
                "canonical_isomeric_smiles": canonical,
                "heavy_atoms": source_mol.GetNumHeavyAtoms(),
                "molecular_weight_RDKit": round(Descriptors.MolWt(source_mol), 3),
                "mw_freebase_ChEMBL": row["mw_freebase"],
                "alogp_ChEMBL": row["alogp"],
                "hba_ChEMBL": row["hba"],
                "hbd_ChEMBL": row["hbd"],
                "psa_ChEMBL": row["psa"],
                "num_ro5_violations_ChEMBL": row["num_ro5_violations"],
                "max_phase_ChEMBL": row["max_phase"],
                "sample_page_offset": row["sample_page_offset"],
                "known_potent_DPP4_annotation": "No pChEMBL >= 6 in saved snapshot; not an inactive label",
            }
        )
    sdf_writer.close()

    if len(table_rows) != PILOT_SIZE:
        raise RuntimeError(
            f"Only {len(table_rows)} conformers could be prepared; fetch more random pages or increase the MaxMin buffer."
        )
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table_rows[0]))
        writer.writeheader()
        writer.writerows(table_rows)

    source_manifest = json.loads((INPUT / "sampling_manifest.json").read_text(encoding="utf-8"))
    manifest = {
        "chembl_db_version": source_manifest["chembl_db_version"],
        "chembl_release_date": source_manifest["chembl_release_date"],
        "source_catalog_count": source_manifest["catalog_distinct_compound_count"],
        "property_filtered_population_count": source_manifest["molecule_query_total_eligible"],
        "random_prefilter_pool_rows": len(pool_rows),
        "unique_structures_after_local_filters": len(candidates),
        "selected_screening_compounds": len(table_rows),
        "3d_embedding_failures_skipped_and_replaced_from_next_MaxMin_rank": embed_failures,
        "MMFF_optimization_count": len(mmff_optimized),
        "MMFF_parameter_unavailable_count": len(mmff_unavailable),
        "MMFF_parameter_unavailable_ids": mmff_unavailable,
        "known_potent_target_compound_count": len(known_active_ids),
        "dpp4_potency_exclusion": "Exclude ChEMBL compound IDs with a standard, nonduplicate DPP4 activity record having pChEMBL >= 6; absence of such a record is not an inactive label.",
        "physicochemical_filters": {
            "ChEMBL_num_ro5_violations": 0,
            "ChEMBL_mw_freebase_Da": [200, 500],
            "ChEMBL_alogp": [-1, 5],
            "heavy_atom_count": [15, 50],
            "net_formal_charge": [-1, 1],
            "allowed_elements": sorted(ALLOWED_ELEMENTS),
            "single_component_only": True,
        },
        "additional_project_specific_exclusions": WARHEAD_SMARTS,
        "diversity_selection": "MaxMin on RDKit Morgan radius 2, 2048-bit fingerprints from the seeded random pre-pool.",
        "random_seed": SEED,
        "3d_conformer_preparation": "RDKit ETKDGv3, seed + MaxMin rank; MMFF minimization when parameters are available. Embedding failures are skipped and replaced by the next MaxMin-ranked structure.",
        "exclusion_counts": dict(exclusions),
        "warning": "This is a prospective screening sample. ChEMBL lack of a potent DPP4 record does not mean a molecule is experimentally inactive.",
        "files": [
            "experiment/03_screening_library/input/chembl37_random_druglike_pool.csv",
            "experiment/03_screening_library/input/chembl37_dpp4_pchembl_ge6_activities.json",
            str(sdf_path.relative_to(ROOT)),
            str(csv_path.relative_to(ROOT)),
        ],
    }
    (OUTPUT / "screening_library_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
