from __future__ import annotations

import json
import gzip
from pathlib import Path

import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem.Scaffolds import MurckoScaffold


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment/03_screening_library/output"
INPUT = OUT / "chembl37_full_catalog_dpp4_qsar_scored.csv.gz"
SEED = 20261219
PER_BAND = 300
SCORE_BANDS = [("near_threshold_6_to_7", 6.0, 7.0), ("moderate_5_to_6", 5.0, 6.0), ("lower_than_5", None, 5.0)]


def scaffold_key(smiles: str, chembl_id: str) -> str:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return f"INVALID:{chembl_id}"
    scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
    return scaffold if scaffold else f"ACYCLIC:{smiles}"


def sample_quantile(pool: pd.DataFrame, quota: int, seed: int) -> pd.DataFrame:
    if len(pool) <= quota:
        selected = pool.copy()
        selected["murcko_scaffold_for_diversity"] = [
            scaffold_key(s, i) for s, i in zip(selected.canonical_smiles, selected.molecule_chembl_id)
        ]
        return selected
    reservoir_n = min(len(pool), max(quota * 30, 3000))
    reservoir = pool.sample(n=reservoir_n, random_state=seed).copy()
    reservoir["murcko_scaffold_for_diversity"] = [
        scaffold_key(s, i) for s, i in zip(reservoir.canonical_smiles, reservoir.molecule_chembl_id)
    ]
    diverse = reservoir.sample(frac=1, random_state=seed).drop_duplicates("murcko_scaffold_for_diversity")
    chosen = diverse.head(quota)
    if len(chosen) < quota:
        rest = reservoir[~reservoir.molecule_chembl_id.isin(chosen.molecule_chembl_id)]
        chosen = pd.concat([chosen, rest.sample(n=quota - len(chosen), random_state=seed)])
    return chosen


def main() -> None:
    data = pd.read_csv(INPUT)
    score_col = "predicted_pchembl_dpp4_qsar"
    panels = []
    rng = SEED
    for band, lower, upper in SCORE_BANDS:
        mask = data[score_col].lt(upper)
        if lower is not None:
            mask &= data[score_col].ge(lower)
        band_data = data.loc[mask].copy()
        band_data["score_quartile"] = pd.qcut(band_data[score_col], q=4, labels=False, duplicates="drop")
        n_quartiles = int(band_data["score_quartile"].nunique())
        quotas = [PER_BAND // n_quartiles] * n_quartiles
        for i in range(PER_BAND % n_quartiles):
            quotas[i] += 1
        parts = []
        for q, quota in enumerate(quotas):
            pool = band_data[band_data.score_quartile == q]
            part = sample_quantile(pool, quota, rng + q)
            parts.append(part)
        panel = pd.concat(parts, ignore_index=True)
        panel["selection_band"] = band
        panel["selection_seed"] = SEED
        panels.append(panel)
        rng += 100

    result = pd.concat(panels, ignore_index=True)
    result = result.drop(columns=["score_quartile"])
    result = result.sort_values(["selection_band", score_col, "molecule_chembl_id"], ascending=[True, False, True])
    result["panel_rank"] = range(1, len(result) + 1)
    output = OUT / "chembl37_dpp4_low_qsar_expansion_panel.csv.gz"
    result.to_csv(output, index=False, compression="gzip")
    summary = {
        "selection_rule": "300 per each of three QSAR score bands; allocated evenly across within-band score quartiles; one per Murcko scaffold where available, then deterministic fill",
        "seed": SEED,
        "panel_size": int(len(result)),
        "input_candidate_count": int(len(data)),
        "bands": {},
        "interpretation": "Exploratory, scaffold-diverse GNINA panel. It is not a representative random estimate of all lower-scoring compounds and does not establish that omitted compounds are inactive.",
        "output": str(output.relative_to(ROOT)),
    }
    for band, _, _ in SCORE_BANDS:
        sub = result[result.selection_band == band]
        summary["bands"][band] = {
            "selected": int(len(sub)),
            "source_candidates": int(sum((data[score_col] >= (6 if band == "near_threshold_6_to_7" else 5 if band == "moderate_5_to_6" else -float("inf"))) & (data[score_col] < (7 if band == "near_threshold_6_to_7" else 6 if band == "moderate_5_to_6" else 5)))),
            "unique_scaffolds_in_panel": int(sub.murcko_scaffold_for_diversity.nunique()),
            "score_min": float(sub[score_col].min()),
            "score_max": float(sub[score_col].max()),
        }
    (OUT / "chembl37_dpp4_low_qsar_expansion_panel_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
