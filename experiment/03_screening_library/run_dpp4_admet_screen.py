"""Run resumable ADMET-AI v2 predictions on the DPP-4 priority queue."""

from __future__ import annotations

import argparse
import gzip
import json
import platform
import sys
import time
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import pandas as pd
import torch
from admet_ai import ADMETModel


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
DEFAULT_INPUT = BASE / "output" / "chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz"
DEFAULT_OUTPUT = BASE / "output"


def atomic_json(path: Path, value: dict) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def predict_resilient(model: ADMETModel, smiles: list[str]) -> tuple[pd.DataFrame, list[dict]]:
    """Predict a batch, recursively isolating structures rejected by the model."""
    try:
        predictions = model.predict(smiles=smiles)
        if isinstance(predictions, dict):
            predictions = pd.DataFrame([predictions], index=[smiles[0]])
        returned = list(predictions.index)
        if len(returned) == len(smiles) and returned == smiles:
            result = predictions.copy()
            result.insert(0, "canonical_smiles", smiles)
            return result.reset_index(drop=True), []

        # ADMET-AI filters invalid molecules internally. Match successful
        # predictions by SMILES and retry only the missing structures.
        result = predictions.copy()
        result.index.name = "canonical_smiles"
        result = result.reset_index()
        result = result.drop_duplicates("canonical_smiles", keep="first")
        present = set(result["canonical_smiles"])
        missing = [item for item in smiles if item not in present]
        errors: list[dict] = []
        for item in missing:
            if item == "":
                errors.append({"canonical_smiles": item, "error": "empty SMILES"})
                continue
            good, bad = predict_resilient(model, [item]) if len(smiles) > 1 else (pd.DataFrame(), [])
            if len(good):
                result = pd.concat([result, good], ignore_index=True)
            else:
                errors.extend(bad or [{"canonical_smiles": item, "error": "model returned no prediction"}])
        return result, errors
    except Exception as exc:  # isolate an exceptional molecule without losing a whole batch
        if len(smiles) == 1:
            return pd.DataFrame(), [{"canonical_smiles": smiles[0], "error": f"{type(exc).__name__}: {exc}"}]
        midpoint = len(smiles) // 2
        left, left_errors = predict_resilient(model, smiles[:midpoint])
        right, right_errors = predict_resilient(model, smiles[midpoint:])
        return pd.concat([left, right], ignore_index=True), left_errors + right_errors


def column_description(name: str) -> tuple[str, str, str]:
    physchem = {
        "molecular_weight": ("물리화학", "분자량", "계산값"),
        "logP": ("물리화학", "분배계수 예측 지표", "계산값"),
        "hydrogen_bond_acceptors": ("물리화학", "수소결합 받개 수", "계산값"),
        "hydrogen_bond_donors": ("물리화학", "수소결합 주개 수", "계산값"),
        "Lipinski": ("물리화학", "Lipinski 규칙 통과 수", "계산값"),
        "QED": ("물리화학", "계량 약물유사성 지표", "계산값"),
        "stereo_centers": ("물리화학", "입체중심 수", "계산값"),
        "tpsa": ("물리화학", "위상 극성 표면적", "계산값"),
        "PAINS_alert": ("구조 경고", "PAINS 구조 경고", "이진 지표"),
        "BRENK_alert": ("구조 경고", "Brenk 구조 경고", "이진 지표"),
        "NIH_alert": ("구조 경고", "NIH 구조 경고", "이진 지표"),
    }
    if name in physchem:
        return physchem[name]
    classification = {
        "AMES", "BBB_Martins", "Bioavailability_Ma", "CYP1A2_Veith", "CYP2C19_Veith",
        "CYP2C9_Substrate_CarbonMangels", "CYP2C9_Veith", "CYP2D6_Substrate_CarbonMangels",
        "CYP2D6_Veith", "CYP3A4_Substrate_CarbonMangels", "CYP3A4_Veith",
        "Carcinogens_Lagunin", "ClinTox", "DILI", "HIA_Hou", "NR-AR-LBD", "NR-AR",
        "NR-AhR", "NR-Aromatase", "NR-ER-LBD", "NR-ER", "NR-PPAR-gamma",
        "PAMPA_NCATS", "Pgp_Broccatelli", "SR-ARE", "SR-ATAD5", "SR-HSE", "SR-MMP",
        "SR-p53", "Skin_Reaction", "hERG",
    }
    label = {
        "AMES": "AMES 변이원성 분류 점수", "BBB_Martins": "혈액뇌장벽 투과 분류 점수",
        "Bioavailability_Ma": "경구 생체이용률 분류 점수", "CYP1A2_Veith": "CYP1A2 저해 분류 점수",
        "CYP2C19_Veith": "CYP2C19 저해 분류 점수", "CYP2C9_Substrate_CarbonMangels": "CYP2C9 기질 분류 점수",
        "CYP2C9_Veith": "CYP2C9 저해 분류 점수", "CYP2D6_Substrate_CarbonMangels": "CYP2D6 기질 분류 점수",
        "CYP2D6_Veith": "CYP2D6 저해 분류 점수", "CYP3A4_Substrate_CarbonMangels": "CYP3A4 기질 분류 점수",
        "CYP3A4_Veith": "CYP3A4 저해 분류 점수", "Carcinogens_Lagunin": "발암성 분류 점수",
        "ClinTox": "임상 독성 분류 점수", "DILI": "약물 유발 간손상 분류 점수",
        "HIA_Hou": "인체 장 흡수 분류 점수", "PAMPA_NCATS": "PAMPA 투과 분류 점수",
        "Pgp_Broccatelli": "P-gp 억제 분류 점수", "Skin_Reaction": "피부 반응 분류 점수",
        "hERG": "hERG 저해 분류 점수",
    }
    for prefix, desc in [("NR-", "핵 수용체 독성 시험 분류 점수"), ("SR-", "스트레스 반응 독성 시험 분류 점수")]:
        if name.startswith(prefix):
            label[name] = desc
    if name in classification:
        return "분류 예측", label.get(name, f"{name} 분류 점수"), "모델 분류 점수(확률 해석 주의)"
    regression = {
        "Caco2_Wang": "Caco-2 세포 투과도 회귀 예측",
        "Clearance_Hepatocyte_AZ": "간세포 청소율 회귀 예측",
        "Clearance_Microsome_AZ": "간 미소체 청소율 회귀 예측",
        "Half_Life_Obach": "반감기 회귀 예측",
        "HydrationFreeEnergy_FreeSolv": "수화 자유에너지 회귀 예측",
        "LD50_Zhu": "급성 독성 LD50 회귀 예측",
        "Lipophilicity_AstraZeneca": "친유성 회귀 예측",
        "PPBR_AZ": "혈장 단백질 결합 회귀 예측",
        "Solubility_AqSolDB": "수용해도 회귀 예측",
        "VDss_Lombardo": "분포용적 회귀 예측",
    }
    if name == "Solubility_AqSolDB":
        return "회귀 예측", regression[name], "log10(mol/L)"
    return "회귀 예측", regression.get(name, name), "모델 원 출력 단위(원 데이터셋 단위 확인 필요)"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--chunk-size", type=int, default=2048)
    args = parser.parse_args()

    input_path = args.input.resolve()
    queue = pd.read_csv(input_path)
    id_column = next((name for name in ("molecule_id", "molecule_chembl_id") if name in queue.columns), None)
    required = {"canonical_smiles"}
    missing = required - set(queue.columns)
    if missing:
        raise ValueError(f"Input is missing required columns: {sorted(missing)}")
    if id_column is None:
        raise ValueError("Input must contain molecule_id or molecule_chembl_id")
    if queue[id_column].duplicated().any():
        raise ValueError(f"Input contains duplicate IDs in {id_column}")
    if queue["canonical_smiles"].isna().any():
        raise ValueError("Input contains missing canonical SMILES")

    unique_smiles = queue["canonical_smiles"].drop_duplicates().tolist()
    output_dir = args.output_dir.resolve()
    chunk_dir = output_dir / "admet_chunks"
    chunk_dir.mkdir(parents=True, exist_ok=True)
    progress_path = output_dir / "admet_run_progress.json"
    errors_path = output_dir / "admet_run_errors.csv"
    final_path = output_dir / "admet_ai_predictions.csv.gz"
    started = time.time()
    started_utc = datetime.now(timezone.utc).isoformat()

    model = ADMETModel(include_physchem=True, drugbank_path=None, num_workers=0)
    total_chunks = (len(unique_smiles) + args.chunk_size - 1) // args.chunk_size
    completed = 0
    error_rows: list[dict] = []
    prediction_columns: list[str] = []
    predicted_structure_count = 0

    for chunk_index, start in enumerate(range(0, len(unique_smiles), args.chunk_size), start=1):
        chunk_smiles = unique_smiles[start : start + args.chunk_size]
        chunk_path = chunk_dir / f"admet_{chunk_index:04d}.csv.gz"
        if chunk_path.exists():
            saved = pd.read_csv(chunk_path)
            saved_smiles = saved["canonical_smiles"].tolist() if "canonical_smiles" in saved else []
            if set(saved_smiles).issubset(set(chunk_smiles)) and len(saved_smiles) + sum(
                1 for item in chunk_smiles if item not in set(saved_smiles)
            ) == len(chunk_smiles):
                prediction_columns = [c for c in saved.columns if c != "canonical_smiles"] or prediction_columns
                predicted_structure_count += len(saved_smiles)
                error_path = chunk_dir / f"admet_{chunk_index:04d}_errors.csv"
                if error_path.exists():
                    error_rows.extend(pd.read_csv(error_path).to_dict("records"))
                completed += 1
                continue
            chunk_path.unlink()

        predictions, chunk_errors = predict_resilient(model, chunk_smiles)
        error_rows.extend(chunk_errors)
        prediction_columns = [c for c in predictions.columns if c != "canonical_smiles"]
        predictions.to_csv(chunk_path, index=False, compression="gzip")
        pd.DataFrame(chunk_errors, columns=["canonical_smiles", "error"]).to_csv(
            chunk_dir / f"admet_{chunk_index:04d}_errors.csv", index=False
        )
        predicted_structure_count += len(predictions)
        completed += 1
        progress = {
            "status": "running",
            "completed_chunks": completed,
            "total_chunks": total_chunks,
            "unique_structures": len(unique_smiles),
            "input_compounds": len(queue),
            "structures_predicted_so_far": predicted_structure_count,
            "errors_in_current_process": len(error_rows),
            "updated_utc": datetime.now(timezone.utc).isoformat(),
        }
        atomic_json(progress_path, progress)
        print(f"ADMET 청크 {chunk_index}/{total_chunks} 완료 ({len(predictions)}개 구조 예측)", flush=True)

    # Rebuild the error table from per-chunk sidecars so a resumed run retains
    # failures already isolated by earlier chunks.
    error_rows = []
    for index in range(1, total_chunks + 1):
        error_path = chunk_dir / f"admet_{index:04d}_errors.csv"
        if error_path.exists():
            error_rows.extend(pd.read_csv(error_path).to_dict("records"))
    pd.DataFrame(error_rows, columns=["canonical_smiles", "error"]).to_csv(errors_path, index=False)

    parts = [pd.read_csv(chunk_dir / f"admet_{i:04d}.csv.gz") for i in range(1, total_chunks + 1)
             if (chunk_dir / f"admet_{i:04d}.csv.gz").exists()]
    predictions = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["canonical_smiles"])
    predictions = predictions.drop_duplicates("canonical_smiles", keep="first")
    collision_columns = (set(queue.columns) & set(predictions.columns)) - {"canonical_smiles"}
    if collision_columns:
        predictions = predictions.rename(columns={name: f"ADMET_{name}" for name in collision_columns})
        prediction_columns = [f"ADMET_{name}" if name in collision_columns else name for name in prediction_columns]
    final = queue.merge(predictions, on="canonical_smiles", how="left", validate="many_to_one")
    final.to_csv(final_path, index=False, compression="gzip")

    if final[id_column].nunique() != len(queue):
        raise RuntimeError(f"Final ADMET output failed ID count validation for {id_column}")
    scored_rows = int(final[prediction_columns].notna().any(axis=1).sum()) if prediction_columns else 0
    map_rows = []
    for column in prediction_columns:
        category, meaning, scale = column_description(column)
        map_rows.append({"column": column, "category": category, "meaning": meaning, "scale_or_unit": scale})
    pd.DataFrame(map_rows).to_csv(output_dir / "admet_column_map.csv", index=False)

    manifest = {
        "status": "completed",
        "model": "ADMET-AI",
        "package_version": version("admet-ai"),
        "chemprop_version": version("chemprop"),
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "operating_system": platform.platform(),
        "device": "CPU (CUDA unavailable in this environment)" if not torch.cuda.is_available() else "CUDA",
        "num_workers": 0,
        "chunk_size_unique_smiles": args.chunk_size,
        "input_file": str(input_path.relative_to(ROOT)) if input_path.is_relative_to(ROOT) else str(input_path),
        "input_compounds": len(queue),
        "id_column": id_column,
        "unique_structures": len(unique_smiles),
        "duplicate_structure_rows": len(queue) - len(unique_smiles),
        "predicted_compounds": scored_rows,
        "compounds_without_predictions": len(queue) - scored_rows,
        "prediction_columns": prediction_columns,
        "started_utc": started_utc,
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(time.time() - started, 2),
        "output_file": str(final_path.relative_to(ROOT)),
        "errors_file": str(errors_path.relative_to(ROOT)),
        "interpretation": "All ADMET values are model predictions and are not experimental evidence or clinical safety conclusions.",
    }
    atomic_json(output_dir / "admet_run_manifest.json", manifest)
    atomic_json(progress_path, {**manifest, "completed_chunks": total_chunks, "total_chunks": total_chunks})
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
