"""Create compact, report-ready figures for scaffold cross-validation."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
PREDICTIONS = BASE / "output" / "dpp4_qsar_scaffold_cv_predictions.csv"
SUMMARY = BASE / "output" / "dpp4_qsar_scaffold_cv_summary.json"
FULL_SCORES = BASE / "output" / "chembl37_full_catalog_dpp4_qsar_scored.csv.gz"
OUT = BASE / "output" / "figures"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with PREDICTIONS.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    observed = np.array([float(row["observed_median_pchembl"]) for row in rows])
    predicted = np.array([float(row["scaffold_cv_predicted_pchembl"]) for row in rows])
    residual = predicted - observed

    plt.rcParams.update({
        "font.family": "Malgun Gothic",
        "font.size": 10,
        "axes.labelsize": 10,
        "axes.titlesize": 11,
        "axes.unicode_minus": False,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), constrained_layout=True)

    ax = axes[0]
    hb = ax.hexbin(observed, predicted, gridsize=35, mincnt=1, cmap="viridis", bins="log")
    low = min(float(observed.min()), float(predicted.min()))
    high = max(float(observed.max()), float(predicted.max()))
    ax.plot([low, high], [low, high], color="#d1495b", linestyle="--", linewidth=1.5, label="완전 일치선")
    ax.set(xlabel="관측 중앙값 pChEMBL", ylabel="교차검증 예측 pChEMBL", title="골격 분할 예측과 관측값")
    ax.legend(frameon=False, loc="upper left")
    fig.colorbar(hb, ax=ax, label="화합물 수 (로그 척도)")

    ax = axes[1]
    ax.hist(residual, bins=35, color="#3b82a0", edgecolor="white", alpha=0.9)
    ax.axvline(0, color="#d1495b", linestyle="--", linewidth=1.5)
    ax.axvline(float(np.median(residual)), color="#f0a202", linewidth=1.5, label=f"중앙값 {np.median(residual):.2f}")
    ax.set(xlabel="예측 - 관측 pChEMBL", ylabel="화합물 수", title="교차검증 잔차 분포")
    ax.legend(frameon=False)
    fig.suptitle(
        f"DPP-4 QSAR 기준 모델 | scaffold 5겹 검증 | MAE {summary['pooled_scaffold_cv_metrics']['mae']:.3f}, R² {summary['pooled_scaffold_cv_metrics']['r2']:.3f}",
        fontsize=12,
    )
    fig.savefig(OUT / "dpp4_qsar_scaffold_cv.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(OUT / "dpp4_qsar_scaffold_cv.pdf", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    folds = summary["fold_metrics"]
    fig, ax = plt.subplots(figsize=(6.4, 3.8), constrained_layout=True)
    x = np.arange(1, len(folds) + 1)
    model_mae = [f["mae"] for f in folds]
    baseline_mae = [f["baseline_mean_mae"] for f in folds]
    width = 0.36
    ax.bar(x - width / 2, model_mae, width, label="랜덤포레스트", color="#3b82a0")
    ax.bar(x + width / 2, baseline_mae, width, label="학습 평균 기준선", color="#c7cdd1")
    ax.set(xticks=x, xlabel="검증 겹", ylabel="MAE (pChEMBL 단위)", title="겹별 오차와 단순 기준선 비교")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    fig.savefig(OUT / "dpp4_qsar_fold_mae.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    import gzip

    with gzip.open(FULL_SCORES, "rt", encoding="utf-8", newline="") as handle:
        full_scores = np.fromiter(
            (float(row["predicted_pchembl_dpp4_qsar"]) for row in csv.DictReader(handle)),
            dtype=np.float32,
        )
    fig, ax = plt.subplots(figsize=(7, 4), constrained_layout=True)
    ax.hist(full_scores, bins=55, color="#3b82a0", edgecolor="white")
    ax.axvline(7.0, color="#d1495b", linestyle="--", linewidth=1.7, label="우선순위 기준 pChEMBL = 7")
    ax.set(xlabel="예측 pChEMBL", ylabel="화합물 수", title="전체 후보 QSAR 점수 분포")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    fig.savefig(OUT / "dpp4_full_library_qsar_scores.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved figures under {OUT}")


if __name__ == "__main__":
    main()
