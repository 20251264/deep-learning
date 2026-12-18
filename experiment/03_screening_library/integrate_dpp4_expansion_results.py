from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment/03_screening_library/output"
RUN_ID = "qsar_below7_expansion_900"
RUN_DIR = OUT / "dpp4_gnina_queue" / RUN_ID


def main() -> None:
    panel = pd.read_csv(OUT / "chembl37_dpp4_low_qsar_expansion_panel.csv.gz")
    gnina = pd.read_csv(RUN_DIR / "gnina_compound_scores.csv")
    retry_summary_path = OUT / "dpp4_gnina_queue" / f"{RUN_ID}_retry" / "retry_summary.json"
    retry_summary = json.loads(retry_summary_path.read_text(encoding="utf-8")) if retry_summary_path.exists() else None
    admet_path = OUT / "admet_low_score_panel" / "admet_ai_predictions.csv.gz"
    admet = pd.read_csv(admet_path)
    result = panel.merge(gnina.drop(columns=["canonical_smiles", "predicted_pchembl_dpp4_qsar"], errors="ignore"),
                         on="molecule_chembl_id", how="left", validate="one_to_one")
    admet_only = admet.drop(columns=[c for c in panel.columns if c in admet.columns and c != "molecule_chembl_id"])
    result = result.merge(admet_only, on="molecule_chembl_id", how="left", validate="one_to_one")
    result["admet_high_score_review_flags"] = result[[c for c in ["AMES", "Carcinogens_Lagunin", "ClinTox", "DILI", "hERG", "Skin_Reaction"] if c in result]].ge(0.8).sum(axis=1)
    result["structure_alert_count"] = result[[c for c in ["PAINS_alert", "BRENK_alert", "NIH_alert"] if c in result]].fillna(0).sum(axis=1)
    result.to_csv(OUT / "dpp4_low_qsar_expansion_integrated.csv.gz", index=False, compression="gzip")

    priority = pd.read_csv(OUT / "dpp4_integrated_priority_results.csv.gz", usecols=["best_CNN_VS"])
    priority_score = priority.best_CNN_VS.dropna()
    threshold95 = float(priority_score.quantile(0.95))
    review_candidates = result[result.best_CNN_VS.gt(threshold95)].sort_values("best_CNN_VS", ascending=False)
    review_candidates.to_csv(OUT / "dpp4_low_qsar_gnina_above_priority_p95_review.csv", index=False)
    bands = {}
    for name, group in result.groupby("selection_band", sort=False):
        scores = group.best_CNN_VS.dropna()
        bands[name] = {
            "panel_compounds": int(len(group)),
            "gnina_scored": int(scores.size),
            "admet_scored": int(group.Solubility_AqSolDB.notna().sum()),
            "median_CNN_VS": float(scores.median()) if len(scores) else None,
            "p95_CNN_VS": float(scores.quantile(0.95)) if len(scores) else None,
            "above_priority_group_p95_count": int(scores.gt(threshold95).sum()),
            "unique_scaffolds": int(group.murcko_scaffold_for_diversity.nunique()),
        }
    summary = {
        "run_id": RUN_ID,
        "panel_size": int(len(result)),
        "gnina_scored_ids": int(result.best_CNN_VS.notna().sum()),
        "gnina_missing_ids": int(result.best_CNN_VS.isna().sum()),
        "3d_retry_recovered": retry_summary["recovered"] if retry_summary else 0,
        "3d_retry_unresolved": retry_summary["unresolved"] if retry_summary else int(result.best_CNN_VS.isna().sum()),
        "3d_retry_unresolved_ids": retry_summary["unresolved_ids"] if retry_summary else [],
        "admet_scored_ids": int(result.Solubility_AqSolDB.notna().sum()),
        "admet_missing_ids": int(result.Solubility_AqSolDB.isna().sum()),
        "priority_group_gnina_p95_reference": threshold95,
        "below_7_compounds_above_priority_group_p95": int(len(review_candidates)),
        "by_qsar_band": bands,
        "interpretation": "Exploratory scaffold-diverse panel only; group summaries do not estimate the full lower-score populations. GNINA and ADMET are model predictions.",
        "integrated_file": "experiment/03_screening_library/output/dpp4_low_qsar_expansion_integrated.csv.gz",
        "above_priority_p95_review_file": "experiment/03_screening_library/output/dpp4_low_qsar_gnina_above_priority_p95_review.csv",
    }
    (OUT / "dpp4_low_qsar_expansion_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 10})
    order = ["lower_than_5", "moderate_5_to_6", "near_threshold_6_to_7"]
    labels = ["pChEMBL <5", "5–6", "6–7"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)
    datasets = [result.loc[result.selection_band == key, "best_CNN_VS"].dropna().values for key in order]
    box = axes[0].boxplot(datasets, tick_labels=labels, showfliers=False, patch_artist=True)
    for patch, color in zip(box["boxes"], ["#F9C74F", "#90BE6D", "#277DA1"]):
        patch.set_facecolor(color)
        patch.set_alpha(0.8)
    axes[0].axhline(threshold95, color="#E76F51", linestyle="--", linewidth=1.4,
                    label=f"우선순위군 GNINA 95백분위 ({threshold95:.2f})")
    axes[0].set(xlabel="QSAR 점수 구간에서 층화·골격 다양성 표집", ylabel="GNINA CNN_VS", title="저점수 패널의 도킹 점수")
    axes[0].legend(frameon=False, fontsize=8)
    for key, label, color in zip(order, labels, ["#F9C74F", "#90BE6D", "#277DA1"]):
        subset = result[result.selection_band == key]
        axes[1].scatter(subset.predicted_pchembl_dpp4_qsar, subset.best_CNN_VS, s=18, alpha=0.6,
                        label=label, color=color, linewidths=0)
    axes[1].set(xlabel="QSAR 예측 pChEMBL", ylabel="GNINA CNN_VS", title="QSAR와 GNINA 비교")
    axes[1].legend(frameon=False, fontsize=8)
    fig.suptitle("QSAR 저점수 확장 패널 — 탐색 표본이며 전체 저점수군을 대표하지 않음", fontsize=12)
    (OUT / "figures").mkdir(exist_ok=True)
    fig.savefig(OUT / "figures/dpp4_low_qsar_expansion.png", dpi=220, bbox_inches="tight")
    plt.close(fig)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
