#!/usr/bin/env python3
"""보고서 4절 집중 비교 후보 5개의 구조 패널 생성.

보고서 작성 모델이 직접 그리면 구조가 캡션 위에 겹쳐 그려지는 문제가 있어,
여백을 확보한 상태로 미리 렌더링해 둔다.

출력: output/figures/dpp4_candidate_structures.png
"""

from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import pandas as pd
from matplotlib import font_manager
from rdkit import Chem, RDLogger
from rdkit.Chem import rdCoordGen
from rdkit.Chem.Draw import rdMolDraw2D

RDLogger.DisableLog("rdApp.*")

HERE = Path(__file__).resolve().parent
OUT = HERE / "output" / "figures" / "dpp4_candidate_structures.png"
TIERS = HERE / "output" / "dpp4_candidate_followup_tiers.csv"
POOL = HERE / "output" / "dpp4_shortlist_review_10.csv"

TEXT_PRIMARY, TEXT_SECONDARY = "#191919", "#666666"
CELL_W, CELL_H = 520, 380


def pick_font() -> str:
    for n in ("Noto Sans CJK KR", "NanumGothic", "Malgun Gothic"):
        try:
            font_manager.findfont(n, fallback_to_default=False)
            return n
        except Exception:
            continue
    return "DejaVu Sans"


def render(smiles: str):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"구조를 읽지 못했습니다: {smiles}")
    # RDKit 기본 좌표는 고리가 많은 구조에서 원자가 겹치게 나오므로 CoordGen으로 다시 만든다.
    rdCoordGen.AddCoords(mol)
    drawer = rdMolDraw2D.MolDraw2DCairo(CELL_W, CELL_H)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 2
    opts.padding = 0.06
    rdMolDraw2D.PrepareAndDrawMolecule(drawer, mol)
    drawer.FinishDrawing()
    return mpimg.imread(BytesIO(drawer.GetDrawingText()))


def main() -> None:
    tiers = pd.read_csv(TIERS)
    pool = pd.read_csv(POOL)[["molecule_chembl_id", "canonical_smiles"]]
    df = tiers.merge(pool, on="molecule_chembl_id", how="left")
    if df["canonical_smiles"].isna().any():
        missing = df.loc[df["canonical_smiles"].isna(), "molecule_chembl_id"].tolist()
        raise RuntimeError(f"SMILES를 찾지 못한 후보: {missing}")

    plt.rcParams.update({"font.family": pick_font(), "figure.facecolor": "white"})
    ncols, nrows = 3, 2
    fig, axes = plt.subplots(nrows, ncols, figsize=(6.9, 4.3), dpi=300)
    axes = axes.ravel()

    for ax, (_, row) in zip(axes, df.iterrows()):
        ax.imshow(render(row["canonical_smiles"]))
        ax.set_axis_off()
        # 구조 그림과 라벨 사이에 충분한 간격을 두어 캡션과 겹치지 않게 한다.
        ax.text(0.5, -0.06, row["molecule_chembl_id"], transform=ax.transAxes,
                fontsize=8.6, color=TEXT_PRIMARY, fontweight="bold", ha="center", va="top")
        ax.text(0.5, -0.17, row["candidate_role"], transform=ax.transAxes,
                fontsize=7.8, color=TEXT_SECONDARY, ha="center", va="top")

    for ax in axes[len(df):]:
        ax.set_axis_off()
        ax.text(0.5, 0.5, "점수와 ADMET 지표는\n본문 표에만 표시", transform=ax.transAxes,
                fontsize=8.0, color=TEXT_SECONDARY, ha="center", va="center", linespacing=1.5)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.08, wspace=0.04, hspace=0.30)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor="white")
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()
