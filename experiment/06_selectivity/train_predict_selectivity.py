#!/usr/bin/env python3
"""DPP-8 / DPP-9 QSAR 학습과 후보 선택성 예측.

왜 하는가
  DPP-4 억제제는 같은 S9B 계열인 DPP-8/DPP-9를 함께 억제할 때 전임상 독성이
  보고되어 왔다. 따라서 DPP-4 결합 예측만으로 후보를 좁히면 계열 선택성을
  보지 못한다. 이 스크립트는 DPP-4 QSAR와 **완전히 같은 표현·모델·검증 방식**으로
  DPP-8·DPP-9 모델을 따로 만들고, 후보의 예측 선택성 마진을 계산한다.

무엇을 하지 않는가
  - 실험 선택성을 측정하지 않는다. 두 모델 예측값의 차이일 뿐이다.
  - 마진에 합격 기준을 두지 않는다. 적용 범위(학습 유사도)와 함께 읽어야 한다.

출력
  output/dpp8_dpp9_qsar_validation.json
  output/dpp4_candidate_selectivity.csv
  output/figures/dpp4_selectivity_prediction.png
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

RDLogger.DisableLog("rdApp.*")

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
INP = HERE / "input"
OUT = HERE / "output"
FIG = OUT / "figures"
SCREEN = EXP / "03_screening_library" / "output"
REINV = EXP / "04_reinvent" / "output"

# DPP-4 기준 모델과 동일한 설정 (03_screening_library/train_validate_dpp4_qsar.py)
SEED = 20261216
N_SPLITS = 5
FP = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)

TEXT_PRIMARY, TEXT_SECONDARY, GRID = "#191919", "#666666", "#e4e4e4"
C_DPP4, C_DPP8, C_DPP9 = "#257de0", "#f47230", "#00b894"


def fp_of(mol):
    return FP.GetFingerprint(mol)


def to_array(fps) -> np.ndarray:
    out = np.zeros((len(fps), 2048), dtype=np.uint8)
    for i, fp in enumerate(fps):
        arr = np.zeros((2048,), dtype=np.uint8)
        DataStructs.ConvertToNumpyArray(fp, arr)
        out[i] = arr
    return out


def load_training(name: str) -> pd.DataFrame:
    """정확한(=) IC50 기록만 사용하고 화합물별 pChEMBL 중앙값으로 통합한다."""
    raw = json.loads((INP / f"chembl37_{name}_activities.json").read_text(encoding="utf-8"))
    per_mol: dict[str, dict] = {}
    for row in raw["activities"]:
        if row.get("standard_relation") != "=":
            continue
        pch, smi, mid = row.get("pchembl_value"), row.get("canonical_smiles"), row.get("molecule_chembl_id")
        if pch is None or not smi or not mid:
            continue
        rec = per_mol.setdefault(mid, {"canonical_smiles": smi, "values": []})
        rec["values"].append(float(pch))

    rows = []
    for mid, rec in per_mol.items():
        mol = Chem.MolFromSmiles(rec["canonical_smiles"])
        if mol is None:
            continue
        scaffold = MurckoScaffold.MurckoScaffoldSmiles(mol=mol, includeChirality=False)
        rows.append({
            "molecule_chembl_id": mid,
            "canonical_smiles": rec["canonical_smiles"],
            "median_pchembl_value": statistics.median(rec["values"]),
            "activity_record_count": len(rec["values"]),
            "murcko_scaffold": scaffold,
        })
    df = pd.DataFrame(rows)
    # 비고리 화합물(빈 골격)은 각각 독립 그룹으로 둔다 (DPP-4 모델과 동일)
    df["group"] = [s if s else f"__acyclic__{i}" for i, s in enumerate(df["murcko_scaffold"])]
    df["exact_ic50_records"] = df["activity_record_count"]
    return df


def validate(df: pd.DataFrame) -> dict:
    mols = [Chem.MolFromSmiles(s) for s in df["canonical_smiles"]]
    X = to_array([fp_of(m) for m in mols])
    y = df["median_pchembl_value"].to_numpy(float)
    groups = df["group"].to_numpy()

    pred = np.zeros_like(y)
    for fold, (tr, te) in enumerate(GroupKFold(n_splits=N_SPLITS).split(X, y, groups)):
        model = RandomForestRegressor(
            n_estimators=500, min_samples_leaf=2, max_features=0.5,
            n_jobs=-1, random_state=SEED + fold,
        )
        model.fit(X[tr], y[tr])
        pred[te] = model.predict(X[te])

    err = np.abs(pred - y)
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return {
        "compounds": int(len(df)),
        "exact_ic50_records": int(df["exact_ic50_records"].sum()),
        "murcko_scaffold_groups": int(df["group"].nunique()),
        "MAE": round(float(err.mean()), 4),
        "RMSE": round(float(np.sqrt(((pred - y) ** 2).mean())), 4),
        "R2": round(1 - ss_res / ss_tot, 4),
        "baseline_mean_MAE": round(float(np.abs(y - y.mean()).mean()), 4),
        "label_median": round(float(np.median(y)), 4),
        "validation": f"{N_SPLITS}-fold GroupKFold grouped by Murcko scaffold; acyclic compounds in their own groups",
    }


def fit_full(df: pd.DataFrame) -> tuple[RandomForestRegressor, list]:
    mols = [Chem.MolFromSmiles(s) for s in df["canonical_smiles"]]
    fps = [fp_of(m) for m in mols]
    model = RandomForestRegressor(
        n_estimators=500, min_samples_leaf=2, max_features=0.5,
        n_jobs=-1, random_state=SEED,
    )
    model.fit(to_array(fps), df["median_pchembl_value"].to_numpy(float))
    return model, fps


def candidates() -> pd.DataFrame:
    pool = pd.read_csv(SCREEN / "dpp4_shortlist_review_10.csv")
    focus = set(pd.read_csv(SCREEN / "dpp4_candidate_followup_tiers.csv")["molecule_chembl_id"])
    a = pd.DataFrame({
        "set": "ChEMBL 후보 풀",
        "id": pool["molecule_chembl_id"],
        "canonical_smiles": pool["canonical_smiles"],
        "dpp4_predicted_pchembl": pool["predicted_pchembl_dpp4_qsar"].astype(float),
        "in_report_focus_set": [i in focus for i in pool["molecule_chembl_id"]],
    })
    rev = pd.read_csv(REINV / "dpp4_reinvent_pareto_review_20.csv")
    b = pd.DataFrame({
        "set": "REINVENT 검토 세트",
        "id": rev["molecule_id"],
        "canonical_smiles": rev["canonical_smiles"],
        "dpp4_predicted_pchembl": rev["QSAR_predicted_pChEMBL"].astype(float),
        "in_report_focus_set": False,
    })
    return pd.concat([a, b], ignore_index=True)


def pick_font() -> str:
    for n in ("Noto Sans CJK KR", "NanumGothic", "Malgun Gothic"):
        try:
            font_manager.findfont(n, fallback_to_default=False)
            return n
        except Exception:
            continue
    return "DejaVu Sans"


def make_figure(cand: pd.DataFrame) -> Path:
    plt.rcParams.update({"font.family": pick_font(), "axes.unicode_minus": False,
                         "figure.facecolor": "white", "axes.facecolor": "white"})
    d = cand.sort_values(["set", "selectivity_margin"], ascending=[True, True]).reset_index(drop=True)

    rows, ypos, headers = [], [], []
    y = 0.0
    for set_name in ["ChEMBL 후보 풀", "REINVENT 검토 세트"]:
        sub = d[d["set"] == set_name]
        if y:
            y -= 0.9
        headers.append((y, f"{set_name} (n={len(sub)})"))
        y -= 0.9
        for _, r in sub.iterrows():
            rows.append(r)
            ypos.append(y)
            y -= 1.0
    bottom = y

    fig, ax = plt.subplots(figsize=(6.9, 5.7), dpi=300)
    for yy, r in zip(ypos, rows):
        lo = min(r["dpp8_predicted_pchembl"], r["dpp9_predicted_pchembl"])
        ax.plot([lo, r["dpp4_predicted_pchembl"]], [yy, yy], color=GRID, linewidth=2.0, zorder=2)
        ax.scatter(r["dpp8_predicted_pchembl"], yy, s=30, color=C_DPP8, zorder=4)
        ax.scatter(r["dpp9_predicted_pchembl"], yy, s=30, color=C_DPP9, zorder=4)
        ax.scatter(r["dpp4_predicted_pchembl"], yy, s=38, color=C_DPP4, zorder=5)
        ax.text(r["dpp4_predicted_pchembl"] + 0.09, yy, f"+{r['selectivity_margin']:.2f}",
                fontsize=7.2, color=TEXT_SECONDARY, va="center")

    for yy, title in headers:
        ax.text(0.0, yy, title, transform=ax.get_yaxis_transform(), fontsize=9.2,
                color=TEXT_PRIMARY, fontweight="bold", va="center")
    ax.text(1.005, 0.6, "선택성 마진\n(클수록 유리)", transform=ax.get_yaxis_transform(),
            fontsize=7.4, color=TEXT_SECONDARY, va="center", ha="left", linespacing=1.3)

    labels = [f"{r['id']}{' ★' if r['in_report_focus_set'] else ''}" for r in rows]
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=7.6, color=TEXT_PRIMARY)
    ax.set_ylim(bottom - 2.3, 0.9)
    ax.set_xlabel("예측 pChEMBL (모델 예측값, 실험 측정 아님)", fontsize=8.8, color=TEXT_SECONDARY)

    # 좋고 나쁨의 방향을 그림 안에서 바로 읽히게 표시한다.
    xmin, xmax = ax.get_xlim()
    arrow_y = bottom - 0.75
    ax.annotate(
        "", xy=(xmax - 0.05, arrow_y), xytext=(xmin + 0.05, arrow_y),
        arrowprops=dict(arrowstyle="-|>", color=C_DPP4, linewidth=1.4), zorder=6,
    )
    ax.text(xmin + 0.08, arrow_y + 0.32, "DPP-8/9도 함께 억제 — 계열 독성 우려",
            fontsize=7.6, color=TEXT_SECONDARY, va="bottom", ha="left")
    ax.text(xmax - 0.08, arrow_y + 0.32, "DPP-4 선택적 — 유리",
            fontsize=7.6, color=C_DPP4, va="bottom", ha="right", fontweight="bold")
    ax.text((xmin + xmax) / 2, arrow_y - 0.40,
            "회색 선 길이 = 선택성 마진. 길수록 DPP-4 쪽으로 치우친 예측이다.",
            fontsize=7.4, color=TEXT_SECONDARY, va="top", ha="center")

    handles = [plt.Line2D([], [], marker="o", linestyle="", color=c, markersize=6, label=l)
               for c, l in [(C_DPP4, "DPP-4 (표적)"), (C_DPP8, "DPP-8 (비표적)"), (C_DPP9, "DPP-9 (비표적)")]]
    ax.legend(handles=handles, fontsize=7.8, frameon=False, ncol=3,
              loc="lower center", bbox_to_anchor=(0.5, 1.0))

    ax.xaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, labelsize=7.8, colors=TEXT_SECONDARY)
    ax.tick_params(axis="y", labelcolor=TEXT_PRIMARY)

    FIG.mkdir(parents=True, exist_ok=True)
    path = FIG / "dpp4_selectivity_prediction.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cand = candidates()
    cand_mols = [Chem.MolFromSmiles(s) for s in cand["canonical_smiles"]]
    cand_fps = [fp_of(m) for m in cand_mols]
    cand_X = to_array(cand_fps)

    validation, models = {}, {}
    for name in ("dpp8", "dpp9"):
        df = load_training(name)
        print(f"{name}: 화합물 {len(df):,}개, 골격 그룹 {df['group'].nunique():,}개", flush=True)
        validation[name] = validate(df)
        print("  검증:", {k: validation[name][k] for k in ("MAE", "RMSE", "R2", "baseline_mean_MAE")}, flush=True)
        model, train_fps = fit_full(df)
        models[name] = (model, train_fps)
        cand[f"{name}_predicted_pchembl"] = model.predict(cand_X).round(4)
        cand[f"max_tanimoto_to_{name}_training"] = [
            round(float(max(DataStructs.BulkTanimotoSimilarity(fp, train_fps))), 4) for fp in cand_fps
        ]

    cand["selectivity_margin"] = (
        cand["dpp4_predicted_pchembl"]
        - cand[["dpp8_predicted_pchembl", "dpp9_predicted_pchembl"]].max(axis=1)
    ).round(4)
    cand = cand.sort_values(["set", "selectivity_margin"], ascending=[True, False])
    cand.to_csv(OUT / "dpp4_candidate_selectivity.csv", index=False)

    summary = {
        "purpose": "DPP-4 선택성 예측. DPP-8/DPP-9 동시 억제는 전임상 독성과 연관이 보고된 계열 이슈이므로 비표적 예측을 따로 계산했다.",
        "targets": {"DPP-4": "CHEMBL284", "DPP-8": "CHEMBL4657", "DPP-9": "CHEMBL4793"},
        "method": (
            "DPP-4 기준 모델과 동일: RDKit Morgan radius 2 / 2048 bit, "
            "RandomForestRegressor(n_estimators=500, min_samples_leaf=2, max_features=0.5), "
            "Murcko scaffold GroupKFold 5겹 내부 검증. 정확한(=) IC50 기록만 사용하고 화합물별 중앙값으로 통합."
        ),
        "random_seed": SEED,
        "validation": validation,
        "selectivity_margin_definition": "predicted DPP-4 pChEMBL − max(predicted DPP-8, predicted DPP-9) pChEMBL",
        "candidate_summary": {
            s: {
                "n": int((cand["set"] == s).sum()),
                "margin_median": round(float(cand.loc[cand["set"] == s, "selectivity_margin"].median()), 3),
                "margin_min": round(float(cand.loc[cand["set"] == s, "selectivity_margin"].min()), 3),
                "margin_max": round(float(cand.loc[cand["set"] == s, "selectivity_margin"].max()), 3),
                "count_margin_le_0": int((cand.loc[cand["set"] == s, "selectivity_margin"] <= 0).sum()),
                "max_tanimoto_to_dpp8_training_median": round(
                    float(cand.loc[cand["set"] == s, "max_tanimoto_to_dpp8_training"].median()), 3),
                "max_tanimoto_to_dpp9_training_median": round(
                    float(cand.loc[cand["set"] == s, "max_tanimoto_to_dpp9_training"].median()), 3),
            } for s in cand["set"].unique()
        },
        "limitations": [
            "마진은 서로 다른 두 모델의 예측값 차이이므로 두 모델의 오차가 함께 실린다. 실험 선택성 측정이 아니다.",
            "DPP-8/DPP-9 모델 검증은 내부 골격 분할 교차검증이며 외부 검증이 아니다.",
            "후보가 DPP-8/DPP-9 학습 분포에서 멀면 예측이 외삽이다. 후보별 최대 Tanimoto를 함께 저장했다.",
            "마진에 합격 기준을 두지 않았다. 자동 탈락이나 선정 근거로 단독 사용하지 않는다.",
        ],
    }
    (OUT / "dpp8_dpp9_qsar_validation.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    print(json.dumps(summary["candidate_summary"], ensure_ascii=False, indent=1))
    print(make_figure(cand))


if __name__ == "__main__":
    main()
