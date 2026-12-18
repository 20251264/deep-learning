"""Fit the validated DPP-4 QSAR baseline and score every filtered ChEMBL candidate."""

from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path

import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import rdFingerprintGenerator
from sklearn.ensemble import RandomForestRegressor


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
TRAINING = BASE / "input" / "chembl37_dpp4_ic50_compound_medians.csv"
CANDIDATES = BASE / "output" / "chembl37_full_catalog_prefiltered_candidates.csv.gz"
OUT = BASE / "output"
SEED = 20261216
BATCH_SIZE = 5000
SCORE_DECIMALS = 4


def main() -> None:
    with TRAINING.open(encoding="utf-8", newline="") as handle:
        train_rows = list(csv.DictReader(handle))
    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    train_mols = [Chem.MolFromSmiles(row["canonical_smiles"]) for row in train_rows]
    train_X = np.asarray([generator.GetFingerprintAsNumPy(mol) for mol in train_mols], dtype=np.uint8)
    train_y = np.asarray([float(row["median_pchembl_value"]) for row in train_rows], dtype=np.float32)

    model = RandomForestRegressor(
        n_estimators=500,
        min_samples_leaf=2,
        max_features=0.5,
        n_jobs=-1,
        random_state=SEED,
    )
    model.fit(train_X, train_y)

    output_path = OUT / "chembl37_full_catalog_dpp4_qsar_scored.csv.gz"
    score_chunks: list[np.ndarray] = []
    total = 0
    invalid = 0
    with gzip.open(CANDIDATES, "rt", encoding="utf-8", newline="") as source, gzip.open(
        output_path, "wt", encoding="utf-8", newline=""
    ) as destination:
        reader = csv.DictReader(source)
        fields = [*reader.fieldnames, "predicted_pchembl_dpp4_qsar"]
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        batch_rows = []
        batch_fp = []

        def flush() -> None:
            nonlocal total
            if not batch_rows:
                return
            X = np.asarray(batch_fp, dtype=np.uint8)
            predictions = model.predict(X).astype(np.float32)
            score_chunks.append(predictions)
            for row, prediction in zip(batch_rows, predictions):
                row["predicted_pchembl_dpp4_qsar"] = f"{prediction:.{SCORE_DECIMALS}f}"
                writer.writerow(row)
            total += len(batch_rows)
            batch_rows.clear()
            batch_fp.clear()
            if total % 100000 < BATCH_SIZE:
                print(f"Scored {total:,} candidates", flush=True)

        for row in reader:
            mol = Chem.MolFromSmiles(row["canonical_smiles"])
            if mol is None:
                invalid += 1
                continue
            batch_rows.append(row)
            batch_fp.append(generator.GetFingerprintAsNumPy(mol))
            if len(batch_rows) >= BATCH_SIZE:
                flush()
        flush()

    scores = np.concatenate(score_chunks) if score_chunks else np.array([], dtype=np.float32)
    thresholds = {str(t): int(np.sum(scores >= t)) for t in (5.0, 5.5, 6.0, 6.5, 7.0, 8.0)}
    summary = {
        "candidate_source": str(CANDIDATES.relative_to(ROOT)),
        "training_source": str(TRAINING.relative_to(ROOT)),
        "model": "RandomForestRegressor, 500 trees; Morgan radius=2, 2048 bits",
        "training_compounds": int(len(train_y)),
        "scoring_seed": SEED,
        "score_serialization_decimal_places": SCORE_DECIMALS,
        "candidate_rows_scored": int(total),
        "invalid_smiles_skipped": int(invalid),
        "prediction_min_max": [float(scores.min()), float(scores.max())] if len(scores) else [],
        "prediction_quantiles_0_25_50_75_90_95_99": [
            float(x) for x in np.quantile(scores, [0, .25, .5, .75, .9, .95, .99])
        ] if len(scores) else [],
        "counts_at_predicted_pchembl_thresholds": thresholds,
        "scored_candidates_csv_gz": str(output_path.relative_to(ROOT)),
        "interpretation": "Predictions are model-based prioritization scores, not measured activity. Scaffold CV is internal and does not establish performance on this large, potentially out-of-domain library; threshold counts are not hit counts.",
    }
    summary_path = OUT / "chembl37_full_catalog_dpp4_qsar_scoring_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
