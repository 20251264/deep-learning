"""Combine DPP-4 pChEMBL records with ChEMBL structures for QSAR evaluation."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem.Scaffolds import MurckoScaffold


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "experiment" / "03_screening_library" / "input"
STRONG = INPUT / "chembl37_dpp4_pchembl_ge6_activities.json"
WEAK = INPUT / "chembl37_dpp4_pchembl_lt6_activities.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_smiles_from_chemreps(path: Path, wanted: set[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            chembl_id = row.get("chembl_id")
            if chembl_id in wanted:
                found[chembl_id] = row.get("canonical_smiles") or ""
                if len(found) == len(wanted):
                    break
    return found


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chemreps", required=True, type=Path, help="ChEMBL 37 chemreps .txt.gz used to recover missing SMILES")
    args = parser.parse_args()
    strong = read_json(STRONG)
    weak = read_json(WEAK)
    strong_rows = strong["activities"]
    weak_rows = weak["activities"]
    all_rows = strong_rows + weak_rows

    smiles_by_id = {
        row["molecule_chembl_id"]: row.get("canonical_smiles", "")
        for row in all_rows
        if row.get("molecule_chembl_id") and row.get("canonical_smiles")
    }
    missing_ids = {
        row["molecule_chembl_id"]
        for row in all_rows
        if row.get("molecule_chembl_id") and not row.get("canonical_smiles")
    }
    recovered = load_smiles_from_chemreps(args.chemreps, missing_ids)
    smiles_by_id.update(recovered)

    all_fields = sorted({key for row in all_rows for key in row})
    long_path = INPUT / "chembl37_dpp4_qsar_activity_dataset.csv"
    valid_rows = []
    with long_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["canonical_smiles", *all_fields])
        writer.writeheader()
        for row in all_rows:
            chembl_id = row.get("molecule_chembl_id", "")
            smiles = smiles_by_id.get(chembl_id, "")
            out = {"canonical_smiles": smiles, **row}
            writer.writerow(out)
            if smiles:
                valid_rows.append(out)

    ic50_by_id: dict[str, list[float]] = defaultdict(list)
    smiles_for_id: dict[str, str] = {}
    for row in valid_rows:
        if row.get("standard_type") != "IC50" or row.get("standard_relation") != "=":
            continue
        if row.get("data_validity_comment") not in (None, "", "None"):
            continue
        value = row.get("pchembl_value")
        if value in (None, ""):
            continue
        chembl_id = row["molecule_chembl_id"]
        ic50_by_id[chembl_id].append(float(value))
        smiles_for_id[chembl_id] = row["canonical_smiles"]

    labels = []
    scaffold_by_id = {}
    train_path = INPUT / "chembl37_dpp4_ic50_compound_medians.csv"
    with train_path.open("w", encoding="utf-8", newline="") as handle:
        fields = ["molecule_chembl_id", "canonical_smiles", "median_pchembl_value", "activity_record_count", "murcko_scaffold"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for chembl_id, values in sorted(ic50_by_id.items()):
            smiles = smiles_for_id[chembl_id]
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                continue
            scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
            median = statistics.median(values)
            labels.append(median)
            scaffold_by_id[chembl_id] = scaffold
            writer.writerow({
                "molecule_chembl_id": chembl_id,
                "canonical_smiles": smiles,
                "median_pchembl_value": f"{median:.4f}",
                "activity_record_count": len(values),
                "murcko_scaffold": scaffold,
            })

    standard_types = Counter(str(row.get("standard_type")) for row in all_rows)
    relation_counts = Counter(str(row.get("standard_relation")) for row in all_rows)
    repeated = sum(len(values) > 1 for values in ic50_by_id.values())
    threshold_counts = {
        "pchembl_ge_6": sum(value >= 6 for value in labels),
        "pchembl_lt_6": sum(value < 6 for value in labels),
    }
    summary = {
        "source_release": "ChEMBL_37",
        "target_chembl_id": "CHEMBL284",
        "records_pchembl_ge6": len(strong_rows),
        "records_pchembl_lt6": len(weak_rows),
        "total_activity_records": len(all_rows),
        "unique_molecule_ids": len({row.get("molecule_chembl_id") for row in all_rows if row.get("molecule_chembl_id")}),
        "unique_molecule_ids_with_smiles": len(smiles_by_id),
        "smiles_recovered_from_chemreps": len(recovered),
        "activity_record_molecule_id_overlap_between_snapshots": len(
            {row.get("molecule_chembl_id") for row in strong_rows}
            & {row.get("molecule_chembl_id") for row in weak_rows}
        ),
        "standard_type_counts": dict(standard_types),
        "standard_relation_counts": dict(relation_counts),
        "ic50_exact_valid_unique_compounds": len(labels),
        "ic50_exact_valid_compounds_with_repeated_records": repeated,
        "ic50_compound_median_pchembl_min_max": [min(labels), max(labels)] if labels else [],
        "ic50_compound_median_pchembl_ge6_lt6": threshold_counts,
        "unique_murcko_scaffolds_ic50": len(set(scaffold_by_id.values())),
        "activity_table": str(long_path.relative_to(ROOT)),
        "ic50_model_table": str(train_path.relative_to(ROOT)),
        "limitation": "Aggregating repeated ChEMBL measurements by median is a modeling choice; scaffold-split validation is required before using predictions to prioritize the full library.",
    }
    (INPUT / "dpp4_qsar_dataset_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
