"""Build an explicitly defined potency-prioritized queue from full-pool QSAR scores."""

from __future__ import annotations

import csv
import gzip
import json
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem.Scaffolds import MurckoScaffold


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
SCORED = BASE / "output" / "chembl37_full_catalog_dpp4_qsar_scored.csv.gz"
OUT = BASE / "output"
THRESHOLD = 7.0


def main() -> None:
    scoring_summary = json.loads((OUT / "chembl37_full_catalog_dpp4_qsar_scoring_summary.json").read_text(encoding="utf-8"))
    cv_summary = json.loads((OUT / "dpp4_qsar_scaffold_cv_summary.json").read_text(encoding="utf-8"))
    pilot_path = OUT / "dpp4_gnina_queue" / "qsar_ge7_pilot10_named" / "gnina_run_summary.json"
    pilot_summary = json.loads(pilot_path.read_text(encoding="utf-8")) if pilot_path.exists() else None
    selected = []
    scaffolds = set()
    with gzip.open(SCORED, "rt", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        for row in reader:
            if float(row["predicted_pchembl_dpp4_qsar"]) < THRESHOLD:
                continue
            mol = Chem.MolFromSmiles(row["canonical_smiles"])
            if mol is None:
                continue
            scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
            scaffolds.add(scaffold or f"ACYCLIC:{row['molecule_chembl_id']}")
            row["murcko_scaffold_for_diversity"] = scaffold
            selected.append(row)

    selected.sort(key=lambda row: float(row["predicted_pchembl_dpp4_qsar"]), reverse=True)
    output_path = OUT / "chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz"
    out_fields = [*fields, "murcko_scaffold_for_diversity", "priority_rank"]
    with gzip.open(output_path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=out_fields)
        writer.writeheader()
        for rank, row in enumerate(selected, start=1):
            row["priority_rank"] = rank
            writer.writerow(row)

    full_precision_ge7 = scoring_summary["counts_at_predicted_pchembl_thresholds"]["7.0"]
    summary = {
        "selection_rule": "include all filtered ChEMBL candidates whose saved four-decimal QSAR score is >= 7.0",
        "interpretation_of_cutoff": "Predicted pChEMBL 7 corresponds approximately to IC50 100 nM; this is a prioritization threshold, not experimental confirmation.",
        "score_storage_precision_decimal_places": 4,
        "full_precision_model_count_ge7_before_score_serialization": full_precision_ge7,
        "rounded_boundary_inclusions_count": len(selected) - full_precision_ge7,
        "rounding_note": "The scorer summary counts float32 predictions before CSV rounding. Queue selection uses the saved four-decimal values, so values just below 7.0 can round to 7.0000 and enter the calculation queue. They are a small over-inclusion, not omitted high-scoring compounds.",
        "input_candidates_scored": scoring_summary["candidate_rows_scored"],
        "selected_for_next_stage": len(selected),
        "fraction_selected": len(selected) / scoring_summary["candidate_rows_scored"],
        "unique_murcko_scaffolds_in_queue": len(scaffolds),
        "gnina_benchmark_linear_runtime_estimate_days": (
            len(selected) * pilot_summary["elapsed_seconds"] / pilot_summary["requested_chunks"] / 10 / 86400
            if pilot_summary else len(selected) * 137.329 / 100 / 86400
        ),
        "benchmark_basis": (
            f"Observed top-ranked 100-compound pilot: {pilot_summary['elapsed_seconds']} sec; 10 concurrent GNINA jobs, CPU 2 per job, exhaustiveness 4, num_modes 3, CNN rescore. Linear extrapolation only, not a guaranteed runtime."
            if pilot_summary else "Prior 100-compound 10-worker benchmark; estimate is a linear extrapolation, not a guaranteed runtime."
        ),
        "scaffold_cv_classification_check_at_pchembl_7": cv_summary["pooled_scaffold_cv_classification_at_7"],
        "output": str(output_path.relative_to(ROOT)),
    }
    (OUT / "chembl37_dpp4_qsar_priority_queue_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
