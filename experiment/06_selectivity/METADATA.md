# 06. DPP-8 / DPP-9 선택성 예측

## 왜 했는가

DPP-4는 세린 프로테아제 S9B 계열에 속하며 같은 계열에 DPP-8·DPP-9가 있습니다. Lankas 등(2005)은 선택적 DPP-8/9 억제제를 2주 랫드 독성시험과 개 급성 내약성 시험에 투여해, 랫드에서 탈모·혈소판감소·망상적혈구감소·비장 비대·다기관 조직병리 변화와 사망을, 개에서 위장관 독성을 보고했고, 임상 후보의 선택성 평가가 이 약물 계열의 안전성 확보에 중요할 수 있다고 결론지었습니다 [Lankas 2005]. 이는 해당 문헌의 **동물 실험 보고값**이며 본 프로젝트의 계산 결과가 아닙니다. 따라서 DPP-4 결합 예측만으로 후보를 좁히면 계열 선택성을 전혀 보지 못합니다. 앞 단계까지의 모델(QSAR·GNINA·ADMET)은 모두 DPP-4 하나만 보거나 표적과 무관한 일반 물성을 보므로, **비표적 예측을 담당하는 모델이 비어 있었습니다.** 이 단계가 그 자리를 채웁니다.

## 무엇을 했는가

- 타겟: DPP-4 `CHEMBL284`(기존), DPP-8 `CHEMBL4657`, DPP-9 `CHEMBL4793`. 모두 사람 단백질, SINGLE PROTEIN 항목입니다.
- ChEMBL 37에서 `standard_type=IC50`, `standard_flag=1`, `potential_duplicate=0` 조건으로 수집했습니다. DPP-8 1,874건, DPP-9 1,482건입니다.
- **DPP-4 기준 모델과 완전히 같은 전처리·표현·모델·검증을 사용했습니다.** 정확한(`=`) IC50만 쓰고 화합물별 pChEMBL 중앙값으로 통합, RDKit Morgan radius 2 / 2048 bit, `RandomForestRegressor(n_estimators=500, min_samples_leaf=2, max_features=0.5)`, Murcko scaffold GroupKFold 5겹. 난수 시드 20261216.
- 두 모델이 다르면 선택성 마진이 모델 차이 때문인지 분자 차이 때문인지 구분할 수 없으므로 설정을 일치시켰습니다.

## 모델 검증 결과 (내부 골격 분할 교차검증)

| 모델 | 학습 화합물 | 골격 그룹 | MAE | RMSE | R² | 평균 기준선 MAE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DPP-4 (기존) | 3,920 | 1,422 | 0.624 | 0.854 | 0.499 | 0.959 |
| DPP-8 | 1,005 | 430 | 0.503 | 0.673 | 0.488 | 0.760 |
| DPP-9 | 680 | 288 | 0.496 | 0.692 | 0.597 | 0.887 |

세 모델 모두 평균 기준선보다 오차가 작았습니다. 학습 규모는 DPP-8·DPP-9가 DPP-4보다 작으므로 예측을 더 조심스럽게 해석합니다.

## 선택성 마진

`선택성 마진 = 예측 DPP-4 pChEMBL − max(예측 DPP-8, 예측 DPP-9) pChEMBL`

| 후보 집합 | 개수 | 마진 중앙값 | 최소 | 최대 | 마진 ≤ 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ChEMBL 후보 풀 | 10 | 2.235 | 0.798 | 3.078 | 0 |
| REINVENT 검토 세트 | 11 | 2.726 | 2.223 | 3.072 | 0 |

**21개 후보 모두 마진이 양수**였습니다. 즉 세 모델 예측상 DPP-4 쪽이 더 높게 나왔습니다.

### 보고서 집중 비교 5개

| ChEMBL ID | DPP-4 | DPP-8 | DPP-9 | 마진 | DPP-8 학습 최대 Tanimoto | DPP-9 학습 최대 Tanimoto |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CHEMBL1739445 | 7.494 | 4.439 | 4.857 | **2.637** | 0.533 | 0.487 |
| CHEMBL1185114 | 7.515 | 4.546 | 4.967 | **2.548** | 0.609 | 0.850 |
| CHEMBL1649911 | 7.204 | 5.282 | 5.023 | 1.922 | 0.319 | 0.319 |
| CHEMBL4781268 | 6.086 | 5.003 | 5.002 | 1.083 | 0.231 | 0.231 |
| CHEMBL5013572 | 6.322 | 5.308 | 4.886 | 1.014 | 0.296 | 0.296 |

- 주 우선 검토 후보 CHEMBL1185114는 마진 2.548로 상위권이었습니다.
- **저 QSAR 확장군에서 올라온 CHEMBL4781268과 CHEMBL5013572는 마진이 1.1 이하로 가장 낮았습니다.** 두 후보는 DPP-8/DPP-9 학습 자료와의 최대 Tanimoto도 0.23–0.30으로 낮아, 마진 값 자체의 불확실성도 큽니다.

## 해석 한계

- 마진은 **서로 다른 두 모델의 예측값 차이**이므로 두 모델의 오차가 함께 실립니다. 실험으로 측정한 선택성이 아닙니다.
- DPP-8·DPP-9 모델 검증은 내부 골격 분할 교차검증이며 **외부 검증이 아닙니다.**
- 후보가 DPP-8/DPP-9 학습 분포에서 멀면 예측이 외삽입니다. 후보별 최대 Tanimoto를 결과 CSV에 함께 저장했으므로 마진과 반드시 같이 읽습니다.
- **마진에 합격 기준을 두지 않았습니다.** 자동 탈락이나 단독 선정 근거로 쓰지 않았습니다.
- ChEMBL에 DPP-8/DPP-9 활성 기록이 없는 것은 비활성이 아니라 미측정·미등록입니다.

## 저장 파일

- 활성자료 스냅샷: `input/chembl37_dpp8_activities.json`, `input/chembl37_dpp9_activities.json`
- 검증·요약: `output/dpp8_dpp9_qsar_validation.json`
- 후보별 예측과 적용 범위: `output/dpp4_candidate_selectivity.csv`
- 그림: `output/figures/dpp4_selectivity_prediction.png`
- 재현 코드: `fetch_dpp8_dpp9_activities.py`, `train_predict_selectivity.py`

## 참고 자료

- ChEMBL 37, European Bioinformatics Institute. 타겟 `CHEMBL284`, `CHEMBL4657`, `CHEMBL4793`. https://www.ebi.ac.uk/chembl/
- [Lankas 2005] Lankas, G. R., Leiting, B., Sinha Roy, R. et al. Dipeptidyl peptidase IV inhibition for the treatment of type 2 diabetes: potential importance of selectivity over dipeptidyl peptidases 8 and 9. *Diabetes* 54, 2988–2994 (2005). doi:10.2337/diabetes.54.10.2988 (PMID 16186403)
