"""Join generated-structure QSAR, ADMET, and GNINA results and summarize review tiers."""

from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem.Scaffolds import MurckoScaffold

rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment/04_reinvent/output"
RUN = BASE / "gnina"
ADMET = BASE / "admet/admet_ai_predictions.csv.gz"


def main() -> None:
    qsar_admet = pd.read_csv(ADMET)
    gnina = pd.read_csv(RUN / "gnina_compound_scores.csv")
    gnina = gnina.rename(columns={
        "best_CNN_VS": "GNINA_CNN_VS",
        "CNNscore_at_best_CNN_VS": "GNINA_CNNscore",
        "CNNaffinity_at_best_CNN_VS": "GNINA_CNNaffinity",
        "minimizedAffinity_at_best_CNN_VS": "GNINA_minimizedAffinity",
    })
    merged = qsar_admet.merge(
        gnina[["molecule_id", "pose_count", "GNINA_CNN_VS", "GNINA_CNNscore",
               "GNINA_CNNaffinity", "GNINA_minimizedAffinity", "docking_status"]],
        on="molecule_id", how="left", validate="one_to_one"
    )
    merged["GNINA_CNN_VS"] = pd.to_numeric(merged["GNINA_CNN_VS"], errors="coerce")
    merged["QSAR_predicted_pChEMBL"] = pd.to_numeric(merged["QSAR_predicted_pChEMBL"], errors="coerce")
    valid = merged.dropna(subset=["QSAR_predicted_pChEMBL", "GNINA_CNN_VS"])
    values = valid[["QSAR_predicted_pChEMBL", "GNINA_CNN_VS"]].to_numpy()
    pareto_mask = np.ones(len(values), dtype=bool)
    for i, point in enumerate(values):
        dominated = np.any(np.all(values >= point, axis=1) & np.any(values > point, axis=1))
        pareto_mask[i] = not dominated
    merged["pareto_qsar_gnina"] = False
    merged.loc[valid.index, "pareto_qsar_gnina"] = pareto_mask
    merged["high_score_admet_review_flags"] = 0
    review_endpoints = [
        "AMES", "ClinTox", "DILI", "hERG", "Carcinogens_Lagunin", "Skin_Reaction",
        "NR-AR-LBD", "NR-AR", "NR-AhR", "NR-Aromatase", "NR-ER-LBD", "NR-ER",
        "NR-PPAR-gamma", "SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53",
    ]
    for col in review_endpoints:
        if col in merged:
            merged["high_score_admet_review_flags"] += (pd.to_numeric(merged[col], errors="coerce") >= 0.8).fillna(False).astype(int)

    fields = list(merged.columns)
    merged.to_csv(BASE / "dpp4_reinvent_integrated_results.csv.gz", index=False, compression="gzip")
    pareto = merged[merged["pareto_qsar_gnina"]].copy()
    pareto = pareto.sort_values(["high_score_admet_review_flags", "GNINA_CNN_VS", "QSAR_predicted_pChEMBL"],
                                ascending=[True, False, False])
    selected = []
    scaffolds = set()
    for _, row in pareto.iterrows():
        mol = Chem.MolFromSmiles(row["canonical_smiles"])
        scaffold = Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol)) if mol else row["canonical_smiles"]
        if scaffold in scaffolds:
            continue
        scaffolds.add(scaffold)
        selected.append(row)
        if len(selected) == 20:
            break
    review = pd.DataFrame(selected)
    review.to_csv(BASE / "dpp4_reinvent_pareto_review_20.csv", index=False)

    counts = merged["generation_methods"].value_counts().to_dict()
    summary = {
        "input_generated_unique_exact_novel_druglike": int(len(merged)),
        "admet_scored": int(merged["DILI"].notna().sum()) if "DILI" in merged else None,
        "gnina_scored": int(merged["GNINA_CNN_VS"].notna().sum()),
        "gnina_unscored": int(merged["GNINA_CNN_VS"].isna().sum()),
        "pose_count_distribution": {str(k): int(v) for k, v in gnina["pose_count"].value_counts(dropna=False).items()},
        "pareto_structures_qsar_vs_gnina": int(merged["pareto_qsar_gnina"].sum()),
        "diverse_pareto_review_set": len(review),
        "high_score_admet_review_flags_threshold": 0.8,
        "review_flag_endpoints": review_endpoints,
        "generation_method_rows": {str(k): int(v) for k, v in counts.items()},
        "interpretation": "Pareto set maximizes predicted QSAR pChEMBL and GNINA CNN_VS independently. It is a computational review aid, not experimental activity. ADMET review flags are model scores, not safety conclusions.",
    }
    (BASE / "dpp4_reinvent_integrated_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
