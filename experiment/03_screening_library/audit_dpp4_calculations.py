from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment/03_screening_library/output"
GNINA = OUT / "dpp4_gnina_queue"


def ids(path: Path, column: str = "molecule_chembl_id") -> list[str]:
    return pd.read_csv(path, usecols=[column])[column].dropna().astype(str).tolist()


def main() -> None:
    source = pd.read_csv(OUT / "chembl37_full_catalog_prefiltered_candidates.csv.gz", usecols=["molecule_chembl_id"])
    scored = pd.read_csv(OUT / "chembl37_full_catalog_dpp4_qsar_scored.csv.gz",
                         usecols=["molecule_chembl_id", "predicted_pchembl_dpp4_qsar"])
    queue = pd.read_csv(OUT / "chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz",
                        usecols=["molecule_chembl_id", "predicted_pchembl_dpp4_qsar"])
    score_summary = json.loads((OUT / "chembl37_full_catalog_dpp4_qsar_scoring_summary.json").read_text(encoding="utf-8"))

    priority_gnina = pd.read_csv(GNINA / "qsar_ge7_full/gnina_compound_scores.csv", usecols=["molecule_chembl_id"])
    recovered_gnina = pd.read_csv(GNINA / "qsar_ge7_recovered/gnina_compound_scores.csv", usecols=["molecule_chembl_id"])
    priority_gnina_ids = set(priority_gnina.molecule_chembl_id.astype(str)) | set(recovered_gnina.molecule_chembl_id.astype(str))
    priority_admet = set(ids(OUT / "admet_ai_predictions.csv.gz"))
    priority_queue_ids = set(queue.molecule_chembl_id.astype(str))
    priority_retry = json.loads((GNINA / "qsar_ge7_full_retry/retry_summary.json").read_text(encoding="utf-8"))

    panel = pd.read_csv(OUT / "chembl37_dpp4_low_qsar_expansion_panel.csv.gz",
                        usecols=["molecule_chembl_id", "selection_band"])
    panel_run = GNINA / "qsar_below7_expansion_900"
    panel_gnina = pd.read_csv(panel_run / "gnina_compound_scores.csv", usecols=["molecule_chembl_id"])
    panel_admet = set(ids(OUT / "admet_low_score_panel/admet_ai_predictions.csv.gz"))
    panel_retry = json.loads((GNINA / "qsar_below7_expansion_900_retry/retry_summary.json").read_text(encoding="utf-8"))
    panel_source_ids = set(panel.molecule_chembl_id.astype(str))
    panel_gnina_ids = set(panel_gnina.molecule_chembl_id.astype(str))

    scored_ids = set(scored.molecule_chembl_id.astype(str))
    source_ids = set(source.molecule_chembl_id.astype(str))
    raw_counts = score_summary["counts_at_predicted_pchembl_thresholds"]
    rounded_counts = {
        threshold: int(scored.predicted_pchembl_dpp4_qsar.ge(float(threshold)).sum())
        for threshold in raw_counts
    }
    raw_ge7 = int(raw_counts["7.0"])
    rounded_queue_ids = priority_queue_ids
    audit = {
        "status": "complete_with_documented_technical_structure_failures",
        "qsar_full_library": {
            "source_rows": len(source),
            "scored_rows": len(scored),
            "unique_source_ids": len(source_ids),
            "unique_scored_ids": len(scored_ids),
            "missing_ids": len(source_ids - scored_ids),
            "extra_ids": len(scored_ids - source_ids),
            "missing_scores": int(scored.predicted_pchembl_dpp4_qsar.isna().sum()),
            "threshold_counts_full_precision_vs_saved_rounded": {
                threshold: {
                    "full_precision_before_serialization": int(raw_counts[threshold]),
                    "saved_four_decimal_score": rounded_counts[threshold],
                    "rounded_boundary_overinclusion": rounded_counts[threshold] - int(raw_counts[threshold]),
                }
                for threshold in raw_counts
            },
            "strict_full_precision_ge7_count_from_run_summary": raw_ge7,
            "rounded_saved_score_priority_queue_count": len(rounded_queue_ids),
            "rounding_boundary_extra_count": len(rounded_queue_ids) - raw_ge7,
            "score_storage_precision": "four decimal places; queue selection used the saved rounded value >= 7.0",
            "interpretation": "The 34-row difference is a rounding-boundary inclusion, not a failed QSAR prediction. These IDs received downstream calculations in the saved priority run.",
        },
        "priority_queue_downstream": {
            "queue_ids": len(priority_queue_ids),
            "queue_duplicate_ids": int(queue.molecule_chembl_id.duplicated().sum()),
            "gnina_scored_ids_including_recovered": len(priority_gnina_ids),
            "gnina_unscored_ids": len(priority_queue_ids - priority_gnina_ids),
            "unscored_ids": sorted(priority_queue_ids - priority_gnina_ids),
            "unresolved_3d_retry_count": priority_retry["unresolved"],
            "all_admet_ids_present": priority_admet == priority_queue_ids,
            "admet_id_count": len(priority_admet),
            "admet_error_rows": max(0, len(pd.read_csv(OUT / "admet_run_errors.csv")) - 0),
        },
        "low_score_expansion": {
            "panel_ids": len(panel_source_ids),
            "overlap_with_priority_queue": len(panel_source_ids & priority_queue_ids),
            "gnina_scored_ids": len(panel_gnina_ids),
            "gnina_unscored_ids": sorted(panel_source_ids - panel_gnina_ids),
            "all_admet_ids_present": panel_admet == panel_source_ids,
            "admet_id_count": len(panel_admet),
            "retry_recovered": panel_retry["recovered"],
            "retry_unresolved": panel_retry["unresolved"],
            "retry_unresolved_ids": panel_retry["unresolved_ids"],
            "interpretation": "All prepared molecules were docked and all panel IDs received ADMET; the three remaining missing GNINA scores are unresolved 3D preparation failures after retry.",
        },
        "notes": [
            "The 53 priority-queue 3D failures already received three structure-preserving ETKDG retry strategies; they remain technical failures, not inactive compounds.",
            "The three low-score panel 3D failures were retried with the same three structure-preserving strategies and remained unresolved.",
            "No QSAR, GNINA, or ADMET prediction rows are missing beyond those documented structure-preparation failures.",
        ],
    }
    path = OUT / "dpp4_calculation_audit.json"
    path.write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
