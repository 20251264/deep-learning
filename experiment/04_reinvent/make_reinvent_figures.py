"""Create compact, readable figures for the REINVENT expansion stage."""

from __future__ import annotations

import csv
import gzip
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import Draw

rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment/04_reinvent/output"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
COLORS = {"de_novo": "#2878B5", "mol2mol": "#E07A32"}


def load(path: Path) -> list[dict[str, str]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = load(OUT / "dpp4_reinvent_generated_scored.csv")
    queue = [row for row in rows if row["passes_same_druglike_prefilter"] == "True"
             and row["novel_vs_available_exact_sets"] == "True"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    bins = np.linspace(3, 10, 29)
    for method in ("de_novo", "mol2mol"):
        vals = [float(r["QSAR_predicted_pChEMBL"]) for r in queue if method in r["generation_methods"].split(";")]
        axes[0].hist(vals, bins=bins, alpha=0.67, color=COLORS[method], label=f"{method.replace('_',' ')} (n={len(vals):,})")
    axes[0].axvline(7, color="#444444", linestyle="--", linewidth=1.3, label="QSAR priority threshold (7)")
    axes[0].set(xlabel="Predicted pChEMBL (QSAR; extrapolative)", ylabel="Generated structures",
                title="Predicted activity scores")
    axes[0].legend(frameon=False, fontsize=9)
    axes[0].grid(axis="y", alpha=0.2)
    axes[1].scatter([float(r["max_training_Tanimoto"]) for r in queue if "de_novo" in r["generation_methods"].split(";")],
                    [float(r["QSAR_predicted_pChEMBL"]) for r in queue if "de_novo" in r["generation_methods"].split(";")],
                    s=22, alpha=0.58, color=COLORS["de_novo"], label="de novo")
    axes[1].scatter([float(r["max_training_Tanimoto"]) for r in queue if "mol2mol" in r["generation_methods"].split(";")],
                    [float(r["QSAR_predicted_pChEMBL"]) for r in queue if "mol2mol" in r["generation_methods"].split(";")],
                    s=24, alpha=0.65, color=COLORS["mol2mol"], label="Mol2Mol")
    axes[1].axhline(7, color="#444444", linestyle="--", linewidth=1.1)
    axes[1].axvline(0.85, color="#777777", linestyle=":", linewidth=1.1)
    axes[1].set(xlabel="Maximum Morgan Tanimoto to QSAR training set",
                ylabel="Predicted pChEMBL (QSAR)", title="Score and training-set similarity")
    axes[1].legend(frameon=False)
    axes[1].grid(alpha=0.2)
    fig.suptitle(f"REINVENT-generated structures passing exact-match and drug-like filters (n={len(queue):,})", fontsize=13)
    fig.savefig(FIG / "dpp4_reinvent_qsar_distribution.png", dpi=240, facecolor="white")
    plt.close(fig)

    top = sorted(queue, key=lambda r: float(r["QSAR_predicted_pChEMBL"]), reverse=True)[:12]
    mols, legends = [], []
    for row in top:
        mol = Chem.MolFromSmiles(row["canonical_smiles"])
        if mol is None:
            continue
        mols.append(mol)
        method = row["generation_methods"].replace("de_novo", "de novo").replace("mol2mol", "Mol2Mol")
        legends.append(f"{row['molecule_id']} | QSAR {float(row['QSAR_predicted_pChEMBL']):.2f} | {method}")
    image = Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(470, 320), legends=legends,
                                 useSVG=False, returnPNG=True)
    (FIG / "dpp4_reinvent_top12_structures.png").write_bytes(image)

    integrated = load(OUT / "dpp4_reinvent_integrated_results.csv.gz")
    docked = [r for r in integrated if r.get("GNINA_CNN_VS") not in (None, "")]
    pareto = [r for r in docked if r.get("pareto_qsar_gnina") == "True"]
    fig, ax = plt.subplots(figsize=(8.2, 5.8), constrained_layout=True)
    for method in ("de_novo", "mol2mol"):
        group = [r for r in docked if method in r["generation_methods"].split(";")]
        ax.scatter([float(r["GNINA_CNN_VS"]) for r in group],
                   [float(r["QSAR_predicted_pChEMBL"]) for r in group],
                   s=19, alpha=.45, color=COLORS[method], label=f"{method.replace('_',' ')} (n={len(group):,})")
    if pareto:
        ax.scatter([float(r["GNINA_CNN_VS"]) for r in pareto],
                   [float(r["QSAR_predicted_pChEMBL"]) for r in pareto],
                   s=72, facecolors="none", edgecolors="#202020", linewidths=1.3,
                   label=f"Pareto set (n={len(pareto)})")
    ax.set(xlabel="GNINA CNN_VS (higher is better; model score)",
           ylabel="QSAR predicted pChEMBL (model score)",
           title=f"Independent model scores for generated structures (docked n={len(docked):,})")
    ax.grid(alpha=.22)
    ax.legend(frameon=False)
    fig.savefig(FIG / "dpp4_reinvent_qsar_gnina_landscape.png", dpi=240, facecolor="white")
    plt.close(fig)

    review = load(OUT / "dpp4_reinvent_pareto_review_20.csv")
    mols, legends = [], []
    for row in review:
        mol = Chem.MolFromSmiles(row["canonical_smiles"])
        if mol is None:
            continue
        mols.append(mol)
        legends.append(f"{row['molecule_id']} | QSAR {float(row['QSAR_predicted_pChEMBL']):.2f} | GNINA {float(row['GNINA_CNN_VS']):.2f}")
    if mols:
        image = Draw.MolsToGridImage(mols, molsPerRow=3, subImgSize=(470, 320), legends=legends,
                                     useSVG=False, returnPNG=True)
        (FIG / "dpp4_reinvent_pareto_structures.png").write_bytes(image)
    print(f"created figures for {len(queue)} passed structures; structure grid={len(mols)}")


if __name__ == "__main__":
    main()
