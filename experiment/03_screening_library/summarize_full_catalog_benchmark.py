"""Summarize full-catalog filter and GNINA throughput benchmarks."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment" / "03_screening_library" / "output"
FILTER_SUMMARY = OUT / "full_catalog_prefilter_summary.json"
N_CANDIDATES = 1_813_583


def read_sdf(paths: list[Path]) -> tuple[dict[str, list[dict[str, float]]], int]:
    by_id: dict[str, list[dict[str, float]]] = {}
    pose_count = 0
    for path in paths:
        for mol in Chem.SDMolSupplier(str(path), removeHs=False):
            if mol is None:
                continue
            pose_count += 1
            chembl_id = mol.GetProp("molecule_chembl_id") if mol.HasProp("molecule_chembl_id") else mol.GetProp("_Name")
            scores = {}
            for key in ("CNN_VS", "CNNscore", "CNNaffinity", "minimizedAffinity"):
                if mol.HasProp(key):
                    scores[key] = float(mol.GetProp(key))
            by_id.setdefault(chembl_id, []).append(scores)
    return by_id, pose_count


def top_scores(paths: list[Path], score_key: str, maximize: bool) -> tuple[dict[str, float], int]:
    poses, pose_count = read_sdf(paths)
    reducer = max if maximize else min
    scores = {
        chembl_id: reducer(values[score_key] for values in per_id if score_key in values)
        for chembl_id, per_id in poses.items()
    }
    return scores, pose_count


def spearman(left: dict[str, float], right: dict[str, float]) -> float:
    ids = sorted(left.keys() & right.keys())
    if len(ids) < 3:
        return float("nan")
    def ranks(values: list[float]) -> list[float]:
        order = sorted(range(len(values)), key=values.__getitem__)
        result = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i + 1
            while j < len(order) and values[order[j]] == values[order[i]]:
                j += 1
            rank = (i + 1 + j) / 2
            for k in order[i:j]:
                result[k] = rank
            i = j
        return result
    a, b = ranks([left[x] for x in ids]), ranks([right[x] for x in ids])
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    numerator = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    denominator = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return numerator / denominator if denominator else float("nan")


def main() -> None:
    filter_summary = json.loads(FILTER_SUMMARY.read_text(encoding="utf-8"))
    runs = {
        "GNINA_default_cpu4": {
            "paths": [OUT / "full_catalog_docking_benchmark_100_docked.sdf"],
            "seconds": 568.8495051, "exhaustiveness": 8, "num_modes": 9, "cpu_per_process": 4, "cnn": "rescore",
        },
        "GNINA_default_cpu16": {
            "paths": [OUT / "full_catalog_docking_benchmark_100_cpu16_docked.sdf"],
            "seconds": 389.1927405, "exhaustiveness": 8, "num_modes": 9, "cpu_per_process": 16, "cnn": "rescore",
        },
        "GNINA_default_two_workers": {
            "paths": [OUT / f"full_catalog_docking_benchmark_50_part{i}_docked.sdf" for i in (1, 2)],
            "seconds": 283.5123146, "exhaustiveness": 8, "num_modes": 9, "cpu_per_process": 8, "cnn": "rescore", "workers": 2,
        },
        "GNINA_default_three_workers": {
            "paths": [OUT / f"full_catalog_docking_benchmark_3way_part{i}_docked.sdf" for i in (1, 2, 3)],
            "seconds": 292.9432815, "exhaustiveness": 8, "num_modes": 9, "cpu_per_process": 6, "cnn": "rescore", "workers": 3,
        },
        "GNINA_mid_two_workers": {
            "paths": [OUT / f"full_catalog_docking_benchmark_50_part{i}_midsearch_docked.sdf" for i in (1, 2)],
            "seconds": 207.7890674, "exhaustiveness": 4, "num_modes": 3, "cpu_per_process": 8, "cnn": "rescore", "workers": 2,
        },
        "Vina_fast_ten_workers": {
            "paths": [OUT / f"full_catalog_docking_benchmark_fast_10way_part{i}_docked.sdf" for i in range(1, 11)],
            "seconds": 53.0191853, "exhaustiveness": 1, "num_modes": 1, "cpu_per_process": 2, "cnn": "none", "workers": 10,
        },
        "GNINA_mid_ten_workers": {
            "paths": [OUT / f"full_catalog_docking_benchmark_gnina_10way_part{i}_docked.sdf" for i in range(1, 11)],
            "seconds": 137.329483, "exhaustiveness": 4, "num_modes": 3, "cpu_per_process": 2, "cnn": "rescore", "workers": 10,
        },
        "GNINA_mid_twenty_workers": {
            "paths": [OUT / f"full_catalog_docking_benchmark_gnina_20way_part{i}_docked.sdf" for i in range(1, 21)],
            "seconds": 142.4478915, "exhaustiveness": 4, "num_modes": 3, "cpu_per_process": 1, "cnn": "rescore", "workers": 20,
        },
    }
    per_run = {}
    scores_by_run = {}
    for name, config in runs.items():
        score_key = "CNN_VS" if config["cnn"] == "rescore" else "minimizedAffinity"
        scores, pose_count = top_scores(config["paths"], score_key, maximize=(score_key == "CNN_VS"))
        scores_by_run[name] = scores
        seconds = float(config["seconds"])
        per_run[name] = {
            **{k: v for k, v in config.items() if k != "paths"},
            "input_compounds": len(scores),
            "output_poses": pose_count,
            "seconds_per_compound": seconds / len(scores),
            "estimated_full_pool_days": seconds / len(scores) * N_CANDIDATES / 86400,
            "ranking_metric": score_key,
        }
    comparisons = {
        "CNN_VS_default_cpu4_vs_mid_ten_workers": spearman(scores_by_run["GNINA_default_cpu4"], scores_by_run["GNINA_mid_ten_workers"]),
        "CNN_VS_mid_ten_vs_twenty_workers": spearman(scores_by_run["GNINA_mid_ten_workers"], scores_by_run["GNINA_mid_twenty_workers"]),
        "CNN_VS_default_cpu4_vs_mid_two_workers": spearman(scores_by_run["GNINA_default_cpu4"], scores_by_run["GNINA_mid_two_workers"]),
        "CNN_VS_default_cpu4_vs_default_two_workers": spearman(scores_by_run["GNINA_default_cpu4"], scores_by_run["GNINA_default_two_workers"]),
        "CNN_VS_default_cpu4_vs_fast_Vina_affinity": spearman(scores_by_run["GNINA_default_cpu4"], scores_by_run["Vina_fast_ten_workers"]),
    }
    summary = {
        "filtered_candidate_count": N_CANDIDATES,
        "prefilter_input_structure_records": filter_summary["counts"]["records_seen"],
        "benchmark_sample_count": 100,
        "benchmark_sampling_seed": 20261216,
        "runs": per_run,
        "spearman_rank_correlations_on_same_100_compounds": comparisons,
        "redocking_validation": {
            "fast_exhaustiveness_1_num_modes_1_RMSD_A": 2.4278100662648923,
            "mid_exhaustiveness_4_num_modes_3_top_pose_RMSD_A": 0.8680145937713258,
            "previous_validated_exhaustiveness_8_num_modes_9_RMSD_A": 0.894920,
        },
        "limits": [
            "The 100-compound runtime sample is small; full-pool projections are linear estimates, not a guaranteed wall time.",
            "The sample has no experimentally inactive controls, so score correlation is not validation of enrichment or hit rate.",
            "The 10-worker Vina-only stage does not use the GNINA CNN and is suitable only as a coarse prioritization experiment pending validation.",
            "GNINA mid settings passed a single-ligand redocking check but still require broader validation before production screening.",
        ],
    }
    (OUT / "full_catalog_docking_benchmark_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (OUT / "full_catalog_docking_benchmark_scores.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["molecule_chembl_id", *runs])
        writer.writeheader()
        all_ids = sorted(set().union(*(scores.keys() for scores in scores_by_run.values())))
        for chembl_id in all_ids:
            writer.writerow({"molecule_chembl_id": chembl_id, **{name: scores.get(chembl_id, "") for name, scores in scores_by_run.items()}})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
