#!/usr/bin/env python3
"""보고서 3.1절 저 QSAR 확장 패널 그림 생성.

보고서 작성 모델이 직접 그린 그림은 좌우 패널의 글자가 겹치고 세로축이
데이터 범위와 맞지 않는 문제가 있었다. 묻는 것은 하나다.
"QSAR 점수가 낮은 구간에서도 도킹 점수가 높은 물질이 나왔는가?"

왼쪽  구간별로 우선순위군 GNINA 95백분위를 넘은 물질 수
오른쪽 구간별 GNINA CNN_VS 분포와 그 95백분위 기준선

출력: output/figures/dpp4_low_qsar_panel.png
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE / "output" / "figures" / "dpp4_low_qsar_panel.png"
SUMMARY = HERE / "output" / "dpp4_low_qsar_expansion_summary.json"
INTEGRATED = HERE / "output" / "dpp4_low_qsar_expansion_integrated.csv.gz"

BANDS = [
    ("lower_than_5", "QSAR < 5"),
    ("moderate_5_to_6", "QSAR 5–6"),
    ("near_threshold_6_to_7", "QSAR 6–7"),
]

TEXT_PRIMARY, TEXT_SECONDARY, GRID = "#191919", "#666666", "#e4e4e4"
C_BAR = "#257de0"
C_REF = "#f47230"


def pick_font() -> str:
    for n in ("Noto Sans CJK KR", "NanumGothic", "Malgun Gothic"):
        try:
            font_manager.findfont(n, fallback_to_default=False)
            return n
        except Exception:
            continue
    return "DejaVu Sans"


def main() -> None:
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    p95 = float(summary["priority_group_gnina_p95_reference"])
    bands = summary["by_qsar_band"]

    df = pd.read_csv(INTEGRATED, usecols=["selection_band", "best_CNN_VS", "docking_status"])
    scored = df[df["best_CNN_VS"].notna()]

    plt.rcParams.update({"font.family": pick_font(), "axes.unicode_minus": False,
                         "figure.facecolor": "white", "axes.facecolor": "white"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.9, 2.9), dpi=300,
                                   gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.38})

    # 왼쪽: 구간별 p95 초과 수
    names = [label for _, label in BANDS]
    counts = [bands[key]["above_priority_group_p95_count"] for key, _ in BANDS]
    scored_n = [bands[key]["gnina_scored"] for key, _ in BANDS]
    x = np.arange(len(BANDS))
    ax1.bar(x, counts, width=0.55, color=C_BAR, zorder=3)
    for xi, c, n in zip(x, counts, scored_n):
        ax1.text(xi, c + 0.45, f"{c}개", ha="center", va="bottom",
                 fontsize=8.4, color=TEXT_PRIMARY, fontweight="bold")
        ax1.text(xi, -1.5, f"도킹 {n}개 중", ha="center", va="top",
                 fontsize=7.2, color=TEXT_SECONDARY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=8.2, color=TEXT_PRIMARY)
    ax1.set_ylim(0, max(counts) * 1.35)
    ax1.set_ylabel("우선순위군 95백분위 초과 수", fontsize=8.2, color=TEXT_SECONDARY)
    ax1.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)

    # 오른쪽: 구간별 CNN_VS 분포
    data = [scored.loc[scored["selection_band"] == key, "best_CNN_VS"].to_numpy() for key, _ in BANDS]
    bp = ax2.boxplot(data, widths=0.5, patch_artist=True, showfliers=False)
    for patch in bp["boxes"]:
        patch.set_facecolor(C_BAR)
        patch.set_alpha(0.28)
        patch.set_edgecolor(C_BAR)
    for part in ("whiskers", "caps", "medians"):
        for item in bp[part]:
            item.set_color(C_BAR)
            item.set_linewidth(1.3)
    rng = np.random.default_rng(20261221)
    for i, vals in enumerate(data, start=1):
        ax2.scatter(i + rng.uniform(-0.13, 0.13, len(vals)), vals, s=3.5,
                    color=C_BAR, alpha=0.18, zorder=2)
    ax2.axhline(p95, color=C_REF, linestyle="--", linewidth=1.2, zorder=4)
    ax2.text(0.55, p95 + 0.12, f"우선순위군 95백분위 {p95:.2f}",
             fontsize=7.4, color=C_REF, va="bottom", ha="left")
    ax2.set_xticklabels(names, fontsize=8.2, color=TEXT_PRIMARY)
    ax2.set_ylabel("GNINA CNN_VS (모델 예측값)", fontsize=8.2, color=TEXT_SECONDARY)
    ax2.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)

    for ax in (ax1, ax2):
        ax.set_axisbelow(True)
        ax.xaxis.grid(False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.tick_params(length=0, labelsize=7.8, colors=TEXT_SECONDARY)
        ax.tick_params(axis="x", labelcolor=TEXT_PRIMARY)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(OUT)
    print({label: {"p95_초과": bands[key]["above_priority_group_p95_count"],
                   "도킹": bands[key]["gnina_scored"],
                   "중앙값": round(bands[key]["median_CNN_VS"], 3)} for key, label in BANDS})


if __name__ == "__main__":
    main()
