#!/usr/bin/env python3
"""합성 접근성(SA score) 계산.

REINVENT가 만든 구조가 실제로 합성 가능한 범위에 있는지 확인하기 위해,
Ertl & Schuffenhauer(2009)의 synthetic accessibility score를 계산한다.
점수는 1(쉬움)~10(어려움) 범위이며, 모델 예측이 아니라 조각 빈도와 구조 복잡도에서
계산하는 결정론적 지표다. 실제 합성 가능 여부의 증명이 아니다.

대상 (모두 전수 계산, 표본 추출 없음)
  1. ChEMBL QSAR 우선순위군 136,935개 — 실제 등록 화합물 기준 분포
  2. REINVENT 생성·필터 통과 구조 1,751개 — 생성 구조 분포
  3. 역할별 후보 풀 10개, REINVENT 대표 검토 세트 11개 — 개별 값

출력
  output/dpp4_sa_score_candidates.csv
  output/dpp4_sa_score_summary.json
  output/figures/dpp4_sa_score_distribution.png
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import RDConfig

RDLogger.DisableLog("rdApp.*")
sys.path.append(os.path.join(RDConfig.RDContribDir, "SA_Score"))
import sascorer  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = HERE / "output"
FIG = OUT / "figures"

SCREEN = EXP / "03_screening_library" / "output"
REINV = EXP / "04_reinvent" / "output"

# SA score 해석 경계. Ertl & Schuffenhauer 원 논문은 고정 합격선을 제시하지 않으므로
# 아래 값은 보고 편의를 위한 구간 표시이며 자동 탈락 기준이 아니다.
EASY_MAX = 3.5
MODERATE_MAX = 6.0

TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e4e4e4"
C_CHEMBL = "#257de0"   # 기존 ChEMBL 화합물
C_REINVENT = "#00b894"  # REINVENT 생성 구조
C_ALERT = "#f47230"


def sa(smiles: str) -> float:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return float("nan")
    return float(sascorer.calculateScore(mol))


def sa_series(smiles) -> np.ndarray:
    return np.array([sa(s) for s in smiles], dtype=float)


def describe(values: np.ndarray) -> dict:
    v = values[~np.isnan(values)]
    return {
        "n": int(v.size),
        "n_failed_parse": int(values.size - v.size),
        "median": round(float(np.median(v)), 3),
        "mean": round(float(np.mean(v)), 3),
        "p05": round(float(np.percentile(v, 5)), 3),
        "p95": round(float(np.percentile(v, 95)), 3),
        "min": round(float(v.min()), 3),
        "max": round(float(v.max()), 3),
        f"fraction_le_{MODERATE_MAX}": round(float((v <= MODERATE_MAX).mean()), 4),
        f"count_gt_{MODERATE_MAX}": int((v > MODERATE_MAX).sum()),
    }


def pick_font() -> str:
    for name in ("Noto Sans CJK KR", "NanumGothic", "Malgun Gothic"):
        try:
            font_manager.findfont(name, fallback_to_default=False)
            return name
        except Exception:
            continue
    return "DejaVu Sans"


def make_figure(chembl: np.ndarray, reinvent: np.ndarray, cand: pd.DataFrame) -> Path:
    plt.rcParams.update({
        "font.family": pick_font(),
        "axes.unicode_minus": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(6.9, 3.2), dpi=300, gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.55}
    )

    bins = np.arange(1.0, 9.01, 0.2)
    ax1.hist(chembl[~np.isnan(chembl)], bins=bins, density=True, color=C_CHEMBL,
             alpha=0.85, label=f"ChEMBL 우선순위군 (n={np.sum(~np.isnan(chembl)):,})", zorder=3)
    ax1.hist(reinvent[~np.isnan(reinvent)], bins=bins, density=True, histtype="step",
             linewidth=2.0, color=C_REINVENT,
             label=f"REINVENT 생성 (n={np.sum(~np.isnan(reinvent)):,})", zorder=4)
    ax1.axvline(MODERATE_MAX, color=TEXT_SECONDARY, linestyle="--", linewidth=1.0, zorder=5)
    ax1.text(MODERATE_MAX + 0.12, ax1.get_ylim()[1] * 0.93, f"SA {MODERATE_MAX}",
             fontsize=7.6, color=TEXT_SECONDARY, va="top")
    ax1.set_xlabel("SA score (1 = 쉬움 … 10 = 어려움)", fontsize=8.6, color=TEXT_SECONDARY)
    ax1.set_ylabel("밀도", fontsize=8.6, color=TEXT_SECONDARY)
    ax1.set_xlim(1.5, 7.2)
    ax1.legend(fontsize=7.4, frameon=False, loc="upper right", bbox_to_anchor=(1.02, 1.16))

    # 21개를 모두 개별 행으로 두면 본문 폭에서 라벨이 뭉개지므로,
    # 보고서가 실제로 다루는 집중 비교 5개만 개별 행으로 두고 나머지는 묶음 행으로 보여준다.
    focus = cand[cand["in_report_focus_set"]].sort_values("sa_score", ascending=False)
    rest_pool = cand[(cand["group"] == "ChEMBL") & (~cand["in_report_focus_set"])]["sa_score"].to_numpy()
    rein = cand[cand["group"] == "REINVENT"]["sa_score"].to_numpy()

    labels, y = [], 0
    for _, r in focus.iterrows():
        colour = C_ALERT if r["sa_score"] > MODERATE_MAX else C_CHEMBL
        ax2.scatter(r["sa_score"], y, s=40, color=colour, zorder=5)
        ax2.text(r["sa_score"], y + 0.34, f"{r['sa_score']:.2f}", fontsize=7.0,
                 color=TEXT_SECONDARY, ha="center", va="bottom", zorder=5)
        labels.append(str(r["id"]))
        y -= 1
    y -= 0.5
    for name, vals, colour in [(f"후보 풀 나머지 {len(rest_pool)}개", rest_pool, C_CHEMBL),
                               (f"REINVENT 검토 {len(rein)}개", rein, C_REINVENT)]:
        ax2.scatter(vals, np.full(len(vals), y), s=26, color=colour, alpha=0.75, zorder=4)
        labels.append(name)
        y -= 1

    ypos = list(range(0, -len(labels), -1))
    ypos = [p if p > -len(focus) else p - 0.5 for p in ypos]
    ax2.axvline(MODERATE_MAX, color=TEXT_SECONDARY, linestyle="--", linewidth=1.0, zorder=2)
    ax2.text(MODERATE_MAX + 0.1, 0.55, f"SA {MODERATE_MAX}", fontsize=7.4,
             color=TEXT_SECONDARY, va="center")
    ax2.set_yticks(ypos)
    ax2.set_yticklabels(labels, fontsize=7.8, color=TEXT_PRIMARY)
    ax2.set_xlabel("SA score (낮을수록 합성 쉬움)", fontsize=8.6, color=TEXT_SECONDARY)
    ax2.set_xlim(1.5, 7.2)
    ax2.set_ylim(y + 0.4, 1.0)

    for ax in (ax1, ax2):
        ax.xaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
        ax.yaxis.grid(False)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(length=0, labelsize=7.8, colors=TEXT_SECONDARY)
    ax2.tick_params(axis="y", labelcolor=TEXT_PRIMARY)

    FIG.mkdir(parents=True, exist_ok=True)
    path = FIG / "dpp4_sa_score_distribution.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    print("1/4 ChEMBL 우선순위군 …", flush=True)
    pri = pd.read_csv(SCREEN / "dpp4_integrated_priority_results.csv.gz",
                      usecols=["molecule_chembl_id", "canonical_smiles"])
    sa_pri = sa_series(pri["canonical_smiles"])

    print("2/4 REINVENT 생성 구조 …", flush=True)
    rein = pd.read_csv(REINV / "dpp4_reinvent_integrated_results.csv.gz",
                       usecols=["molecule_id", "canonical_smiles"])
    sa_rein = sa_series(rein["canonical_smiles"])

    print("3/4 후보 개별 값 …", flush=True)
    pool = pd.read_csv(SCREEN / "dpp4_shortlist_review_10.csv")
    tiers = pd.read_csv(SCREEN / "dpp4_candidate_followup_tiers.csv")
    focus = set(tiers["molecule_chembl_id"])
    pool_rows = pd.DataFrame({
        "group": "ChEMBL",
        "id": pool["molecule_chembl_id"],
        "label": [f"{i}{' ★' if i in focus else ''}" for i in pool["molecule_chembl_id"]],
        "canonical_smiles": pool["canonical_smiles"],
        "in_report_focus_set": [i in focus for i in pool["molecule_chembl_id"]],
    })

    rev = pd.read_csv(REINV / "dpp4_reinvent_pareto_review_20.csv")
    rev_rows = pd.DataFrame({
        "group": "REINVENT",
        "id": rev["molecule_id"],
        "label": rev["molecule_id"],
        "canonical_smiles": rev["canonical_smiles"],
        "in_report_focus_set": False,
    })

    cand = pd.concat([pool_rows, rev_rows], ignore_index=True)
    cand["sa_score"] = sa_series(cand["canonical_smiles"]).round(3)
    cand["sa_band"] = pd.cut(cand["sa_score"], [0, EASY_MAX, MODERATE_MAX, 10],
                             labels=["쉬움", "보통", "어려움"])
    cand.to_csv(OUT / "dpp4_sa_score_candidates.csv", index=False)

    print("4/4 요약·그림 …", flush=True)
    summary = {
        "metric": "RDKit SA score (Ertl & Schuffenhauer 2009), 1=easy to 10=hard",
        "rdkit_contrib_module": "SA_Score/sascorer.py",
        "interpretation_bands_note": (
            "구간 경계 3.5 / 6.0은 보고 편의용 표시이며 원 논문의 합격 기준이 아니다. "
            "SA score는 모델 예측이 아니라 조각 빈도 기반 결정론적 지표이고, "
            "실제 합성 경로나 수율을 보장하지 않는다."
        ),
        "chembl_priority_group": describe(sa_pri),
        "reinvent_generated_filtered": describe(sa_rein),
        "candidate_pool_10": describe(cand.loc[cand["group"] == "ChEMBL", "sa_score"].to_numpy()),
        "reinvent_review_set_11": describe(cand.loc[cand["group"] == "REINVENT", "sa_score"].to_numpy()),
        "inputs": {
            "chembl_priority_group": "experiment/03_screening_library/output/dpp4_integrated_priority_results.csv.gz",
            "reinvent_generated": "experiment/04_reinvent/output/dpp4_reinvent_integrated_results.csv.gz",
            "candidate_pool": "experiment/03_screening_library/output/dpp4_shortlist_review_10.csv",
            "reinvent_review_set": "experiment/04_reinvent/output/dpp4_reinvent_pareto_review_20.csv",
        },
    }
    (OUT / "dpp4_sa_score_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    fig_path = make_figure(sa_pri, sa_rein, cand)
    print(json.dumps({k: summary[k] for k in
                      ("chembl_priority_group", "reinvent_generated_filtered",
                       "candidate_pool_10", "reinvent_review_set_11")},
                     ensure_ascii=False, indent=1))
    print(fig_path)


if __name__ == "__main__":
    main()
