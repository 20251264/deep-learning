"""Evaluate a Morgan-fingerprint random-forest baseline with scaffold splits."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import rdFingerprintGenerator
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    roc_auc_score,
    recall_score,
)
from sklearn.model_selection import GroupKFold


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "experiment" / "03_screening_library" / "input" / "chembl37_dpp4_ic50_compound_medians.csv"
OUTPUT = ROOT / "experiment" / "03_screening_library" / "output"
SEED = 20261216
N_SPLITS = 5


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with INPUT.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    valid_rows = []
    features = []
    y = []
    groups = []
    for row in rows:
        mol = Chem.MolFromSmiles(row["canonical_smiles"])
        if mol is None:
            continue
        valid_rows.append(row)
        features.append(generator.GetFingerprintAsNumPy(mol))
        y.append(float(row["median_pchembl_value"]))
        groups.append(row["murcko_scaffold"] or f"ACYCLIC:{row['molecule_chembl_id']}")

    X = np.asarray(features, dtype=np.uint8)
    y_array = np.asarray(y, dtype=np.float32)
    groups_array = np.asarray(groups, dtype=object)
    if len(set(groups)) < N_SPLITS:
        raise ValueError("고유 scaffold 수가 교차검증 겹 수보다 적습니다.")

    predictions = np.full(len(y_array), np.nan, dtype=np.float32)
    fold_metrics = []
    splitter = GroupKFold(n_splits=N_SPLITS)
    for fold, (train_idx, test_idx) in enumerate(splitter.split(X, y_array, groups_array), start=1):
        model = RandomForestRegressor(
            n_estimators=500,
            min_samples_leaf=2,
            max_features=0.5,
            n_jobs=-1,
            random_state=SEED + fold,
        )
        model.fit(X[train_idx], y_array[train_idx])
        pred = model.predict(X[test_idx])
        predictions[test_idx] = pred
        fold_metrics.append({
            "fold": fold,
            "train_compounds": int(len(train_idx)),
            "test_compounds": int(len(test_idx)),
            "test_scaffolds": int(len(set(groups_array[test_idx]))),
            "mae": float(mean_absolute_error(y_array[test_idx], pred)),
            "rmse": float(np.sqrt(mean_squared_error(y_array[test_idx], pred))),
            "r2": float(r2_score(y_array[test_idx], pred)),
            "baseline_mean_mae": float(mean_absolute_error(y_array[test_idx], np.full(len(test_idx), y_array[train_idx].mean()))),
        })

    if np.isnan(predictions).any():
        raise RuntimeError("모든 화합물에 교차검증 예측값을 생성하지 못했습니다.")
    pooled = {
        "mae": float(mean_absolute_error(y_array, predictions)),
        "rmse": float(np.sqrt(mean_squared_error(y_array, predictions))),
        "r2": float(r2_score(y_array, predictions)),
        "baseline_mean_mae": float(np.mean([m["baseline_mean_mae"] for m in fold_metrics])),
    }
    class_checks = {}
    for threshold in (6.0, 7.0):
        observed_active = (y_array >= threshold).astype(int)
        predicted_active = (predictions >= threshold).astype(int)
        class_checks[str(int(threshold))] = {
            "observed_positive_compounds": int(observed_active.sum()),
            "predicted_positive_compounds": int(predicted_active.sum()),
            "precision": float(precision_score(observed_active, predicted_active)),
            "recall": float(recall_score(observed_active, predicted_active)),
            "f1": float(f1_score(observed_active, predicted_active)),
            "balanced_accuracy": float(balanced_accuracy_score(observed_active, predicted_active)),
            "confusion_matrix_tn_fp_fn_tp": [int(x) for x in confusion_matrix(observed_active, predicted_active).ravel()],
        }

    pred_path = OUTPUT / "dpp4_qsar_scaffold_cv_predictions.csv"
    with pred_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "molecule_chembl_id", "canonical_smiles", "murcko_scaffold",
            "observed_median_pchembl", "scaffold_cv_predicted_pchembl", "absolute_error",
        ])
        writer.writeheader()
        for row, observed, predicted in zip(valid_rows, y_array, predictions):
            writer.writerow({
                "molecule_chembl_id": row["molecule_chembl_id"],
                "canonical_smiles": row["canonical_smiles"],
                "murcko_scaffold": row["murcko_scaffold"],
                "observed_median_pchembl": f"{observed:.4f}",
                "scaffold_cv_predicted_pchembl": f"{predicted:.4f}",
                "absolute_error": f"{abs(observed-predicted):.4f}",
            })

    summary = {
        "task": "continuous pChEMBL regression; exact valid IC50 compound medians",
        "target_chembl_id": "CHEMBL284",
        "dataset": str(INPUT.relative_to(ROOT)),
        "n_compounds": int(len(y_array)),
        "n_unique_scaffolds": int(len(set(groups))),
        "features": "RDKit Morgan fingerprint, radius=2, 2048 bits",
        "model": "RandomForestRegressor(n_estimators=500, min_samples_leaf=2, max_features=0.5)",
        "validation": f"{N_SPLITS}-fold GroupKFold grouped by Murcko scaffold; acyclic compounds assigned unique groups",
        "random_seed": SEED,
        "pooled_scaffold_cv_metrics": pooled,
        "pooled_scaffold_cv_classification_at_6": class_checks["6"],
        "pooled_scaffold_cv_classification_at_7": class_checks["7"],
        "scaffold_cv_average_precision_at_6": float(average_precision_score(y_array >= 6, predictions)),
        "scaffold_cv_roc_auc_at_6": float(roc_auc_score(y_array >= 6, predictions)),
        "fold_metrics": fold_metrics,
        "interpretation": "Model estimates are computational predictions, not experimental activity. A random forest may not extrapolate reliably to chemotypes outside the training distribution.",
        "predictions_csv": str(pred_path.relative_to(ROOT)),
    }
    summary_path = OUTPUT / "dpp4_qsar_scaffold_cv_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
