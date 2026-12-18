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
GNINA = OUT / "dpp4_gnina_queue"
FIGURES = OUT / "figures"
RISK_COLUMNS = ["AMES", "Carcinogens_Lagunin", "ClinTox", "DILI", "hERG", "Skin_Reaction"]


def main() -> None:
    queue = pd.read_csv(OUT / "chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz")
    main_docking = pd.read_csv(GNINA / "qsar_ge7_full/gnina_compound_scores.csv")
    retry_path = GNINA / "qsar_ge7_recovered/gnina_compound_scores.csv"
    retry = pd.read_csv(retry_path) if retry_path.exists() else pd.DataFrame(columns=main_docking.columns)
    docking = pd.concat([main_docking, retry], ignore_index=True)
    docking = docking.drop_duplicates("molecule_chembl_id", keep="first")
    admet = pd.read_csv(OUT / "admet_ai_predictions.csv.gz")

    if queue["molecule_chembl_id"].duplicated().any():
        raise ValueError("우선순위 큐에 중복 ChEMBL ID가 있습니다.")
    if admet["molecule_chembl_id"].duplicated().any():
        raise ValueError("ADMET 결과에 중복 ChEMBL ID가 있습니다.")
    if docking["molecule_chembl_id"].duplicated().any():
        raise ValueError("GNINA 결과에 중복 ChEMBL ID가 있습니다.")

    result = queue.merge(
        docking.drop(columns=["canonical_smiles", "predicted_pchembl_dpp4_qsar"], errors="ignore"),
        on="molecule_chembl_id",
        how="left",
        validate="one_to_one",
    )
    admet_only = admet.drop(columns=[c for c in queue.columns if c in admet.columns and c != "molecule_chembl_id"])
    result = result.merge(admet_only, on="molecule_chembl_id", how="left", validate="one_to_one")

    result["gnina_rank"] = result["best_CNN_VS"].rank(method="min", ascending=False).astype("Int64")
    result["gnina_percentile"] = result["best_CNN_VS"].rank(pct=True, ascending=True)
    available_risk = [c for c in RISK_COLUMNS if c in result.columns]
    for column in available_risk:
        result[f"flag_{column}"] = result[column].ge(0.8)
    flag_cols = [f"flag_{c}" for c in available_risk]
    result["admet_high_score_review_flags"] = result[flag_cols].sum(axis=1).astype("int8")
    alert_cols = [c for c in ["PAINS_alert", "BRENK_alert", "NIH_alert"] if c in result.columns]
    result["structure_alert_count"] = result[alert_cols].fillna(0).sum(axis=1).astype("int8")
    result["review_group"] = np.select(
        [result["best_CNN_VS"].isna(), result["admet_high_score_review_flags"].gt(0)],
        ["도킹 미완료: 3D 구조 미복구", "도킹 점수 상위 검토 + ADMET 경고 확인"],
        default="도킹 점수 상위 검토",
    )

    output = OUT / "dpp4_integrated_priority_results.csv.gz"
    result.to_csv(output, index=False, compression="gzip")
    scored = result[result["best_CNN_VS"].notna()].copy()
    top = scored.sort_values(["best_CNN_VS", "predicted_pchembl_dpp4_qsar"], ascending=False).head(100)
    top.to_csv(OUT / "dpp4_top100_gnina_review.csv", index=False)

    summary = {
        "status": "complete",
        "scope": "QSAR pChEMBL >= 7 priority queue",
        "queue_ids": int(result["molecule_chembl_id"].nunique()),
        "admet_ids": int(admet["molecule_chembl_id"].nunique()),
        "admet_missing_ids_after_merge": int(result["Solubility_AqSolDB"].isna().sum()),
        "gnina_scored_ids_including_recovered": int(scored["molecule_chembl_id"].nunique()),
        "gnina_missing_ids": int(result["best_CNN_VS"].isna().sum()),
        "gnina_poses": int(result["pose_count"].fillna(0).sum()),
        "ids_with_any_high_admet_review_score_ge_0_8": int(result["admet_high_score_review_flags"].gt(0).sum()),
        "ids_with_any_structural_alert": int(result["structure_alert_count"].gt(0).sum()),
        "gnina_cnn_vs_quantiles_scored": {
            str(q): float(scored["best_CNN_VS"].quantile(q)) for q in [0.05, 0.25, 0.5, 0.75, 0.95]
        },
        "admet_review_score_threshold": 0.8,
        "admet_review_columns": available_risk,
        "interpretation": "GNINA and ADMET outputs are model predictions. Review flags are screening aids, not validated safety or efficacy cutoffs.",
        "integrated_file": str(output.relative_to(ROOT)),
        "top_review_file": str((OUT / "dpp4_top100_gnina_review.csv").relative_to(ROOT)),
    }
    (OUT / "dpp4_integrated_screening_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 10})
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)
    rng = np.random.default_rng(20261219)
    sample = scored.iloc[rng.choice(len(scored), min(12000, len(scored)), replace=False)]
    risk = sample["admet_high_score_review_flags"].gt(0)
    axes[0].scatter(sample.loc[~risk, "predicted_pchembl_dpp4_qsar"], sample.loc[~risk, "best_CNN_VS"],
                    s=8, alpha=0.25, c="#277DA1", linewidths=0, label="고위험 점수 경고 없음")
    axes[0].scatter(sample.loc[risk, "predicted_pchembl_dpp4_qsar"], sample.loc[risk, "best_CNN_VS"],
                    s=9, alpha=0.35, c="#E76F51", linewidths=0, label="ADMET 점수 경고 확인")
    axes[0].set(xlabel="QSAR 예측 pChEMBL", ylabel="GNINA CNN_VS (높을수록 우선 검토)", title="활성 예측과 도킹 점수")
    axes[0].legend(frameon=False, fontsize=8)

    counts = [len(queue), len(scored), int(result["admet_high_score_review_flags"].gt(0).sum())]
    labels = ["QSAR 우선순위군", "GNINA 점수 있음", "ADMET 경고 점수 ≥0.8\n(검토 표식)"]
    bars = axes[1].bar(labels, counts, color=["#577590", "#43AA8B", "#F9C74F"])
    axes[1].bar_label(bars, labels=[f"{n:,}" for n in counts], padding=3, fontsize=9)
    axes[1].set_title("단계별 결과 범위")
    axes[1].set_ylabel("화합물 수")
    axes[1].tick_params(axis="x", labelrotation=12)
    axes[1].set_ylim(0, max(counts) * 1.15)

    endpoint_rates = result[available_risk].ge(0.8).mean().sort_values() * 100
    axes[2].barh(endpoint_rates.index, endpoint_rates.values, color="#E76F51")
    axes[2].set(title="ADMET 경고 점수 ≥0.8 비율", xlabel="해당 점수 구간 물질 비율 (%)")
    axes[2].set_xlim(0, max(5, endpoint_rates.max() * 1.18))
    for index, value in enumerate(endpoint_rates.values):
        axes[2].text(value + 0.4, index, f"{value:.1f}%", va="center", fontsize=8)
    fig.suptitle("DPP-4 QSAR 우선순위군 통합 결과 — 예측값은 실험 결과가 아님", fontsize=13)
    FIGURES.mkdir(exist_ok=True, parents=True)
    fig.savefig(FIGURES / "dpp4_integrated_priority_results.png", dpi=220, bbox_inches="tight")
    plt.close(fig)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
