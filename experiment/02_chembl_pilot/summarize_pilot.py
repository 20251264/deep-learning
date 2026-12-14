"""Summarize ChEMBL positive-control pilot docking outputs and runtime."""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from math import dist
from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "02_chembl_pilot"
INPUT_CSV = BASE / "input" / "dpp4_positive_control_pilot_24.csv"
INPUT_SDF = BASE / "input" / "dpp4_positive_control_pilot_24.sdf"
DOCKED_SDF = BASE / "output" / "dpp4_positive_control_pilot_24_docked.sdf"
CONSOLE = BASE / "output" / "gnina_console.log"
EXIT = BASE / "output" / "run_exit.txt"
REFERENCE_SDF = ROOT / "experiment" / "01_structure_validation" / "input" / "2iit_872_reference.sdf"


def centroid(mol: Chem.Mol) -> tuple[float, float, float]:
    conf = mol.GetConformer()
    n = mol.GetNumHeavyAtoms()
    return tuple(sum(conf.GetAtomPosition(i)[axis] for i, atom in enumerate(mol.GetAtoms()) if atom.GetAtomicNum() > 1) / n for axis in range(3))


def main() -> None:
    with INPUT_CSV.open(encoding="utf-8", newline="") as handle:
        controls = {row["molecule_chembl_id"]: row for row in csv.DictReader(handle)}

    poses_by_id: dict[str, list[Chem.Mol]] = defaultdict(list)
    for mol in Chem.SDMolSupplier(str(DOCKED_SDF), removeHs=True):
        if mol is not None:
            chembl_id = mol.GetProp("ChEMBL_ID") if mol.HasProp("ChEMBL_ID") else mol.GetProp("_Name")
            poses_by_id[chembl_id].append(mol)

    ref = Chem.SDMolSupplier(str(REFERENCE_SDF), removeHs=True)[0]
    ref_center = centroid(ref)
    result_rows = []
    for chembl_id, control in controls.items():
        poses = poses_by_id.get(chembl_id, [])
        if not poses:
            result_rows.append({**control, "poses_returned": 0, "GNINA_CNNscore": "", "GNINA_CNNaffinity": "", "GNINA_minimizedAffinity_kcal_mol": "", "pose_centroid_distance_to_reference_A": ""})
            continue
        top = max(poses, key=lambda pose: float(pose.GetProp("CNNscore")))
        result_rows.append(
            {
                **control,
                "poses_returned": len(poses),
                "GNINA_CNNscore": top.GetProp("CNNscore"),
                "GNINA_CNNaffinity": top.GetProp("CNNaffinity"),
                "GNINA_minimizedAffinity_kcal_mol": top.GetProp("minimizedAffinity"),
                "pose_centroid_distance_to_reference_A": f"{dist(centroid(top), ref_center):.4f}",
            }
        )

    metrics_path = BASE / "output" / "pilot_docking_metrics.csv"
    with metrics_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result_rows[0]))
        writer.writeheader()
        writer.writerows(result_rows)

    console = CONSOLE.read_text(encoding="utf-16")
    run_text = EXIT.read_text(encoding="utf-8")
    wall_seconds = float(re.search(r"wall_seconds=([0-9.]+)", run_text).group(1))
    with INPUT_SDF.open(encoding="utf-8") as handle:
        input_molecule_count = handle.read().count("$$$$")
    warning_lines = [line.strip() for line in console.splitlines() if "initial pose not within box" in line]
    warning_ids = sorted({match.group(1) for line in warning_lines if (match := re.search(r"(CHEMBL\d+)\s+\|", line))})
    estimated_days = 2_921_148 * (wall_seconds / max(input_molecule_count, 1)) / 86_400
    summary = {
        "chembl_release": "ChEMBL_37 (2026-05-01)",
        "target": "CHEMBL284 / human DPP4",
        "role": "positive-control and throughput pilot only; not an unbiased screening sample and not candidate ranking evidence",
        "selected_controls": input_molecule_count,
        "eligible_unique_structures_before_diversity_pick": 1549,
        "gnina_output_molecules": len(poses_by_id),
        "gnina_output_poses": sum(map(len, poses_by_id.values())),
        "poses_per_input_min": min((len(poses) for poses in poses_by_id.values()), default=0),
        "poses_per_input_max": max((len(poses) for poses in poses_by_id.values()), default=0),
        "missing_output_ids": sorted(set(controls) - set(poses_by_id)),
        "extra_output_ids": sorted(set(poses_by_id) - set(controls)),
        "wall_seconds_including_docker_startup": wall_seconds,
        "seconds_per_input_compound_naive_mean": wall_seconds / max(input_molecule_count, 1),
        "compounds_per_hour_naive_mean": input_molecule_count * 3600 / wall_seconds,
        "full_chembl_2_921_148_compound_naive_sequential_days": estimated_days,
        "full_chembl_projection_note": "Naive linear extrapolation from 24 active controls; not a forecast because this set is biased and omits data-download, preparation, failures, parallel scheduling, and molecule-size variation.",
        "openbabel_receptor_aromatic_kekulization_warning": "Failed to kekulize aromatic bonds" in console,
        "initial_pose_outside_box_warning_messages": len(warning_lines),
        "unique_ids_with_initial_pose_outside_box_warning": warning_ids,
        "all_output_centroids_within_10A_of_co_crystal_ligand_centroid": all(float(row["pose_centroid_distance_to_reference_A"]) < 10 for row in result_rows if row["pose_centroid_distance_to_reference_A"]),
        "metrics_file": str(metrics_path.relative_to(ROOT)),
    }
    summary_path = BASE / "output" / "pilot_runtime_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
