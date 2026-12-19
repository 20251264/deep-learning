"""Summarize GNINA poses into one score row per input compound."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
rdBase.DisableLog("rdApp.error")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="qsar_ge7_pilot10_named")
    parser.add_argument("--run-dir", type=Path, default=None, help="Optional directory containing GNINA chunk files")
    args = parser.parse_args()
    run_dir = (args.run_dir or BASE / "output" / "dpp4_gnina_queue" / args.run_id).resolve()
    prep = json.loads((run_dir / "preparation_manifest.json").read_text(encoding="utf-8"))
    input_by_id = {}
    scores_by_id = defaultdict(list)
    for chunk in prep["chunks"]:
        source = run_dir / chunk["file"]
        for mol in Chem.SDMolSupplier(str(source), removeHs=False):
            if mol:
                id_prop = "molecule_id" if mol.HasProp("molecule_id") else "molecule_chembl_id"
                if not mol.HasProp(id_prop):
                    continue
                molecule_id = mol.GetProp(id_prop)
                input_by_id[molecule_id] = {
                    "molecule_id": molecule_id,
                    "canonical_smiles": mol.GetProp("canonical_smiles") if mol.HasProp("canonical_smiles") else "",
                    "predicted_pchembl_dpp4_qsar": mol.GetProp("predicted_pchembl_dpp4_qsar") if mol.HasProp("predicted_pchembl_dpp4_qsar") else "",
                }
        result_path = source.with_name(f"{source.stem}_gnina.sdf")
        if not result_path.exists():
            continue
        for mol in Chem.SDMolSupplier(str(result_path), removeHs=False, sanitize=False):
            if mol is None:
                continue
            id_prop = "molecule_id" if mol.HasProp("molecule_id") else "molecule_chembl_id"
            if not mol.HasProp(id_prop):
                continue
            molecule_id = mol.GetProp(id_prop)
            props = mol.GetPropsAsDict()
            scores_by_id[molecule_id].append({key: float(props[key]) for key in ("CNN_VS", "CNNscore", "CNNaffinity", "minimizedAffinity") if key in props})

    output_csv = run_dir / "gnina_compound_scores.csv"
    fields = [
        "molecule_id", "canonical_smiles", "predicted_pchembl_dpp4_qsar",
        "pose_count", "best_CNN_VS", "CNNscore_at_best_CNN_VS", "CNNaffinity_at_best_CNN_VS",
        "minimizedAffinity_at_best_CNN_VS", "best_minimizedAffinity", "docking_status",
    ]
    with output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for molecule_id, base_row in input_by_id.items():
            poses = scores_by_id.get(molecule_id, [])
            best = max(poses, key=lambda pose: pose.get("CNN_VS", float("-inf"))) if poses else {}
            writer.writerow({
                **base_row,
                "pose_count": len(poses),
                "best_CNN_VS": best.get("CNN_VS", ""),
                "CNNscore_at_best_CNN_VS": best.get("CNNscore", ""),
                "CNNaffinity_at_best_CNN_VS": best.get("CNNaffinity", ""),
                "minimizedAffinity_at_best_CNN_VS": best.get("minimizedAffinity", ""),
                "best_minimizedAffinity": min((pose.get("minimizedAffinity", float("inf")) for pose in poses), default=""),
                "docking_status": "scored" if poses else "no_pose_or_missing_output",
            })

    summary = {
        "run_id": args.run_id,
        "input_compounds": len(input_by_id),
        "compounds_with_scored_poses": sum(bool(scores_by_id.get(molecule_id)) for molecule_id in input_by_id),
        "compounds_without_scored_pose": sum(not bool(scores_by_id.get(molecule_id)) for molecule_id in input_by_id),
        "total_scored_poses": sum(len(poses) for poses in scores_by_id.values()),
        "poses_per_compound_distribution": {
            str(count): sum(len(scores_by_id.get(molecule_id, [])) == count for molecule_id in input_by_id)
            for count in sorted({len(scores_by_id.get(chembl_id, [])) for chembl_id in input_by_id})
        },
        "compound_score_csv": str(output_csv.relative_to(ROOT)),
        "primary_ranking_metric": "maximum GNINA CNN_VS among returned poses; model score, not measured binding affinity",
    }
    summary_path = run_dir / "gnina_score_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
