#!/usr/bin/env python3
"""DPP-4 가상 스크리닝 퍼널 그림 생성.

보고서 3절에 쓰는 단계별 후보 수 그림을 만든다. 막대 길이가 실제 통과 수에
비례하도록 로그 축을 사용하고, 각 막대 끝에 실제 숫자를 라벨로 표시한다.
숫자는 모두 아래 SOURCES에 적은 실행 결과 파일에서 가져온 값이며, 이 스크립트는
수치를 새로 계산하지 않는다.

출력: output/figures/dpp4_screening_funnel.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE / "output" / "figures" / "dpp4_screening_funnel.png"

# 수치 출처 (모두 저장소 내 실행 결과)
SOURCES = {
    "catalog / with_structure / prefiltered": "METADATA.md 13행, 32행",
    "qsar_priority_queue / gnina_scored / unscored": "output/dpp4_calculation_audit.json",
    "low_qsar_panel": "output/dpp4_low_qsar_expansion_summary.json",
    "reinvent": "experiment/04_reinvent/output/dpp4_reinvent_generation_summary.json, dpp4_reinvent_integrated_summary.json",
    "candidate_pool": "output/dpp4_shortlist_review_10.csv (역할별 후보 10개)",
}

# (라벨, 값, 보조 주석)
MAIN = [
    ("ChEMBL 37 등록 분자",              2_921_148, ""),
    ("구조(SMILES) 확보",                2_897_819, "구조 없음 23,329"),
    ("RDKit 물성 필터 통과\n= QSAR 전량 점수화", 1_813_583, ""),
    ("QSAR 점수 ≥ 7 우선순위군",          136_935,  "ADMET 전량 예측"),
    ("GNINA 도킹 점수 확보",              136_882,  "3D 미복구 53"),
    ("역할별 후보 풀",                    10,       "집중 비교 5"),
]

LOW = [
    ("저점수 탐색 패널",                  900,  "QSAR 3개 구간 × 300"),
    ("GNINA 도킹 점수 확보",              897,  "3D 미복구 3"),
    ("우선순위군 p95 초과",                25,   "p95 = 6.150"),
]

REINVENT = [
    ("REINVENT 생성 유효 구조",           2_494, "de novo 1,941 / Mol2Mol 553"),
    ("동일 필터 통과·중복 제외",           1_751, "신규 Murcko 골격 799"),
    ("GNINA 도킹 점수 확보",              1_745, "3D 미복구 6"),
    ("대표 검토 세트",                     11,   "Pareto 12"),
]

GROUPS = [
    ("본류: ChEMBL 전체 스크리닝", MAIN,     "#257de0"),
    ("분기 1: QSAR 저점수 확장",   LOW,      "#f47230"),
    ("분기 2: REINVENT 구조 생성", REINVENT, "#00b894"),
]

TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e4e4e4"


def pick_font() -> str:
    for name in ("Noto Sans CJK KR", "NanumGothic", "Malgun Gothic", "AppleGothic"):
        try:
            font_manager.findfont(name, fallback_to_default=False)
            return name
        except Exception:
            continue
    return "DejaVu Sans"


def build() -> Path:
    plt.rcParams.update({
        "font.family": pick_font(),
        "axes.unicode_minus": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })

    # 위에서 아래로 읽히도록 y 좌표를 역순으로 쌓는다.
    rows = []          # (y, label, value, note, color)
    headers = []       # (y, text, color)
    y = 0.0
    for gi, (title, items, color) in enumerate(GROUPS):
        if gi:
            y -= 0.75  # 그룹 사이 간격
        headers.append((y, title, color))
        y -= 0.80
        for label, value, note in items:
            rows.append((y, label, value, note, color))
            y -= 1.0
    bottom = y

    fig, ax = plt.subplots(figsize=(6.9, 4.9), dpi=300)

    for yy, _label, value, _note, color in rows:
        ax.barh(yy, value, left=1, height=0.58, color=color, zorder=3)

    # 막대 끝 바깥에 실제 수치 라벨
    for yy, _label, value, note, _color in rows:
        txt = f"{value:,}"
        ax.text(value * 1.35, yy, txt, va="center", ha="left",
                fontsize=9.0, color=TEXT_PRIMARY, zorder=4)
        if note:
            ax.text(value * 1.35, yy - 0.42, note, va="center", ha="left",
                    fontsize=7.6, color=TEXT_SECONDARY, zorder=4)

    for yy, title, color in headers:
        ax.text(0.0, yy, title, va="center", ha="left", fontsize=9.6,
                color=color, fontweight="bold", zorder=4,
                transform=ax.get_yaxis_transform())

    ax.set_xscale("log")
    ax.set_xlim(1, 1.1e7)
    ax.set_ylim(bottom + 0.05, 0.95)
    ax.set_yticks([r[0] for r in rows])
    ax.set_yticklabels([r[1] for r in rows], fontsize=8.8, color=TEXT_PRIMARY)
    ax.set_xticks([1e1, 1e2, 1e3, 1e4, 1e5, 1e6])
    ax.set_xticklabels(["10", "100", "1,000", "1만", "10만", "100만"],
                       fontsize=8.4, color=TEXT_SECONDARY)
    ax.set_xlabel("화합물 수 (로그 눈금)", fontsize=9.0, color=TEXT_SECONDARY, labelpad=6)

    ax.xaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
    ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.tick_params(axis="x", length=0)
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())

    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return OUT


if __name__ == "__main__":
    print(build())
