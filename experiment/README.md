# 실험 기록

`experiment/`에는 DPP-4 가상 스크리닝 프로젝트의 계산 입력, 결과, 실행 조건과 시각화용 표를 저장합니다. 모델 점수는 계산 예측값이며 실제 약효가 확인된 결과가 아닙니다.

## 지금까지 진행한 단계

| 단계 | 진행 상황 | 기록 위치 |
| --- | --- | --- |
| 질병·타겟·구조 선정 | 제2형 당뇨병 타겟으로 사람 DPP-4를 선택하고, PDB 2IIT의 A 체인과 기준 리간드 872를 사용하기로 결정 | `../skill/SKILL.md`, `structures/` |
| GNINA 재도킹 점검 | 기준 리간드로 9개 자세를 계산. 최고 순위 자세의 대칭성을 고려한 중원자 RMSD는 약 0.916 Å | `01_structure_validation/` |
| 전체 스크리닝 후보 풀 구성 | ChEMBL 37의 전체 등록 화합물 2,921,148개 중 MOL 구조가 제공된 2,897,819개를 처리해, 1,813,583개가 저비용 구조·물성 기준을 통과 | `03_screening_library/` |
| 전체 스크리닝 계산 | 전체 풀 QSAR 점수화 후 136,935개 우선순위군에 GNINA·ADMET 계산. GNINA 본 계산 43.38시간, 복구 도킹 결과는 별도 집계 | `03_screening_library/METADATA.md` |
| DPP-4 QSAR | 물리화학 필터 통과 후보 1,813,583개 전체 예측 완료. pChEMBL 예측값 ≥7은 계산 자원 배분용 우선순위 기준 | `03_screening_library/output/chembl37_full_catalog_dpp4_qsar_scored.csv.gz` |
| GNINA·ADMET | 저장 QSAR 점수(소수 넷째 자리) 기준 우선순위군 도킹 136,882개 점수 완료, ADMET 136,935개 예측 완료. 3D 미복구 53개 별도 기록 | 통합 결과 및 실행 요약은 `03_screening_library/output/` |
| 저점수 구간 확장 | QSAR 내부 검증의 pChEMBL ≥7 재현율이 74.5%이고 전체 ChEMBL에 대한 외부 검증이 아니므로, 낮은 점수도 모두 버리지 않고 6–7, 5–6, 5 미만에서 각 300개씩 탐색. 897개 GNINA 점수 및 900개 ADMET 예측 완료. 3개 미복구, 표본에서 우선순위군 GNINA 95백분위 초과 25개 | `03_screening_library/output/dpp4_low_qsar_expansion_summary.json` |
| REINVENT 구조 확장 | de novo와 Mol2Mol에서 유효 구조 2,494개 생성. 프로젝트 비교자료와 정확히 겹치지 않고 동일 약물유사성 필터를 통과한 1,751개 모두 ADMET, 1,745개 GNINA 계산 완료. 6개는 3D 구조 미복구 | `04_reinvent/METADATA.md` |
| 합성 접근성 점검 | RDKit SA score를 우선순위군 136,935개와 REINVENT 생성 구조 1,751개에 전수 계산. 생성 구조 중앙값 2.849로 기존 ChEMBL 우선순위군 3.154보다 낮았고, 후보 풀 10개와 REINVENT 검토 11개는 모두 SA 6.0 이하 | `05_synthetic_accessibility/METADATA.md` |
| DPP-8/9 선택성 예측 | DPP-4와 동일한 Morgan+RF·골격 분할 검증으로 DPP-8(CHEMBL4657)·DPP-9(CHEMBL4793) 모델을 학습(MAE 0.503 / 0.496). 후보 21개 모두 선택성 마진 양수. 저 QSAR 확장군 후보 2개는 마진 1.1 이하이고 학습 유사도도 낮음 | `06_selectivity/METADATA.md` |
| REINVENT 계산상 검토 후보 | QSAR·GNINA 독립 점수의 파레토 구조 12개, Murcko 골격을 고려한 검토 목록 11개. 모델 예측 기반 계산 검토이며 실험 활성을 뜻하지 않음 | `04_reinvent/output/` |

## ChEMBL 후보 풀 구성 및 처리량 점검

- 전체 ChEMBL 37 구조 자료 중 SMILES가 있는 2,897,819개를 읽고 구조·물성 기준을 적용해 1,813,583개 후보를 만들었습니다. 전체 자료를 무작위 표본 6,000개로 제한하지 않았습니다.
- DPP-4 억제제에 알려진 니트릴 계열을 고려해 반응성 작용기는 일괄 제거하지 않고 표지만 남겼습니다.
- 전체 후보에는 빠른 QSAR 점수를 계산했고, 저장된 pChEMBL 점수(소수 넷째 자리) ≥7인 136,935개를 GNINA 우선순위군으로 사용했습니다. 반올림 전 정확한 ≥7은 136,901개이며, 경계 직하 34개가 반올림으로 추가 포함됐지만 이들도 후속 계산을 받았습니다. QSAR 저점수 구간 탐색 표본에서는 25개가 우선순위군 GNINA 95백분위를 넘었습니다. 이는 탐색 신호이며 전체 저점수군을 대표하지 않습니다. 계산상 검토 목록은 10개 후보 풀 중 5개를 집중 비교했고, 약효가 실험적으로 확정된 최종 물질은 없습니다.

## 폴더 구성

```text
experiment/
  structures/                 # 선정 및 비교 대상 단백질 구조
  01_structure_validation/    # 수용체·기준 리간드 준비와 재도킹 점검
  03_screening_library/       # 전체 후보 필터링, QSAR, GNINA, ADMET 및 저점수 탐색 표본
  04_reinvent/                # Mol2Mol/de novo 생성 및 생성 구조의 후속 모델 계산
  05_synthetic_accessibility/ # RDKit SA score 합성 접근성 전수 계산 및 분포 비교
  06_selectivity/             # DPP-8/DPP-9 QSAR 학습과 후보 선택성 마진 예측
```

## DPP-4 QSAR 학습자료 준비 (2026-12)

수백만 구조에 GNINA 3D 도킹을 모두 적용하기 전에, 전체 후보를 낮은 계산 비용으로 우선순위화할 수 있도록 표적 특이 QSAR 학습자료를 준비했습니다. ChEMBL 37에서 사람 DPP-4(CHEMBL284)의 표준화·중복 제거 활성 기록 중 pChEMBL 값이 있는 자료를 수집했습니다. QSAR는 도킹을 대체하거나 실제 활성을 보장하지 않습니다.

| 항목 | 결과 |
| --- | ---: |
| 전체 활성 기록 | 4,932 |
| 고유 화합물 ID | 4,421 |
| 구조(SMILES)가 연결된 고유 화합물 | 4,417 |
| 정확한 IC50 기록을 중앙값으로 통합한 학습 후보 | 3,920 |
| IC50 화합물 자료의 고유 Murcko 골격 | 1,410 |
| 중앙값 pChEMBL ≥ 6 / < 6 | 3,246 / 674 |

구조 계열이 겹친 채 무작위로 학습·평가 자료를 나누면 성능이 과대평가될 수 있어 Murcko 골격 기준 분할 검증을 사용했습니다. pChEMBL ≥6은 알려진 활성 기록을 바탕으로 한 운영상 구분이며, <6도 실험적 비활성을 뜻하지 않습니다. 서로 다른 실험법·문헌의 측정치를 합쳤고 반복 기록은 화합물별 중앙값으로 통합했으므로, 예측 점수는 실험값이 아닙니다.

자료 생성 재현 명령:

```powershell
python experiment/03_screening_library/fetch_dpp4_activity_training_data.py
python experiment/03_screening_library/prepare_dpp4_qsar_dataset.py --chemreps C:\Users\DS\deep-learning\cache\chembl_37_chemreps.txt.gz
```

자세한 원자료 출처·조회 조건·파일 목록은 `03_screening_library/METADATA.md`를, 계산 요약은 `03_screening_library/input/dpp4_qsar_dataset_summary.json`을 참고하세요.

각 단계 폴더의 `METADATA.md`에서 데이터 출처, 프로그램과 버전, 실행 조건, 결과, 한계를 확인할 수 있습니다. 아직 정하지 않은 프로젝트 항목은 `../skill/SKILL.md`를 참고하세요.

## 실험 기록에 포함할 설명

각 단계의 기록에는 재현 정보뿐 아니라 다음 설명도 포함합니다.

- **왜 진행했는지:** 해결하려는 질문이나 앞 단계에서 남은 불확실성
- **무엇을 했는지:** 선택한 자료·모델·기준과 그 이유
- **무엇을 얻었는지:** 실제 결과, 확인된 문제와 제외·통과 수
- **다음 단계와의 연결:** 결과가 다음 결정에 어떤 영향을 주는지
- **한계:** 결과만으로 알 수 없는 점과 추가 확인이 필요한 사항

결과가 없거나 단계를 생략한 경우에도 그 이유와 현재 상태를 기록합니다. 이후의 모든 실험 기록에도 이 원칙을 적용합니다.

## DPP-4 활성자료 QSAR 기준 모델 결과

ChEMBL 37 사람 DPP-4 활성자료에서 정확한 IC50 측정값을 화합물별 중앙값으로 통합한 3,920개를 사용했습니다. RDKit Morgan 지문(radius 2, 2048 bit)을 입력으로 하는 랜덤포레스트 회귀 모델을 만들고, Murcko 골격 기준 5겹 GroupKFold로 평가했습니다.

| 지표 | 골격 분할 교차검증 |
| --- | ---: |
| MAE | 0.624 pChEMBL |
| RMSE | 0.854 pChEMBL |
| R² | 0.499 |
| 단순 학습 평균 기준선 MAE | 0.959 pChEMBL |

기준선보다 예측 오차는 작았지만, 새로운 화학 계열에 대한 예측은 여전히 불확실합니다. pChEMBL 오차 0.624는 대략 수 배의 IC50 차이에 해당할 수 있으므로, 점수를 실제 효능으로 해석하지 않습니다. 전체 라이브러리 점수화는 다음 단계에서 후보 우선순위 자료로만 만들고, 검증 성능과 구조 계열 적용 범위를 함께 살펴본 뒤 GNINA 처리 규모를 정합니다.

- 예측·검증 요약: `03_screening_library/output/dpp4_qsar_scaffold_cv_summary.json`
- 화합물별 out-of-fold 예측: `03_screening_library/output/dpp4_qsar_scaffold_cv_predictions.csv`
- 시각화: `03_screening_library/output/figures/dpp4_qsar_scaffold_cv.png`, `dpp4_qsar_fold_mae.png`
- 재현 스크립트: `03_screening_library/train_validate_dpp4_qsar.py`, `plot_dpp4_qsar_validation.py`


## 전체 라이브러리 QSAR 예측과 GNINA 후보군

1,813,583개 전체 후보를 QSAR로 점수화했으며 실패한 SMILES는 없었습니다. 예측 pChEMBL 중앙값은 6.248입니다. 저장 점수는 소수 넷째 자리로 반올림되어 있고, 이 저장값 ≥7 기준 136,935개(7.55%)를 GNINA 큐에 넣었습니다. 반올림 전 정확한 ≥7은 136,901개이며, 34개가 경계에서 추가 포함됐습니다. 이 큐에는 71,385개 Murcko 골격이 있습니다. pChEMBL 7은 IC50 약 100 nM의 예측 경계에 대응하는 운영상 우선순위 기준입니다. scaffold CV에서 정밀도 83.7%, 재현율 74.5%였지만 전체 라이브러리에 대한 외부 검증은 아니므로 탈락 후보를 비활성으로 단정하지 않습니다. 전체 ID 대조와 경계 처리 결과는 `03_screening_library/output/dpp4_calculation_audit.json`에 있습니다.

GNINA 설정은 `exhaustiveness=4`, `num_modes=3`, `CNN rescore`, 10개 병렬 작업(작업당 CPU 2개), `autobox_add=8`입니다. 실제 전체 실행 시간은 아래 완료 결과에 기록했습니다.

## GNINA 전체 도킹 결과

전체 도킹이 완료되었습니다. 본 계산 137개 청크에서 136,867개 화합물이 점수를 얻어 410,601개 자세를 생성했고, 3D 재시도로 복구한 15개도 별도 도킹해 자세 45개를 얻었습니다. 따라서 통합 점수 완료는 136,882개, 전체 자세는 410,646개입니다. 실행 시간 43.38시간은 본 계산 기준입니다.

3D 생성 실패 68개를 재시도해 15개를 복구했고, 복구 분자는 별도 도킹에서 45개 자세를 얻었습니다. 끝내 복구되지 않은 53개는 구조 준비 실패로 기록하고 도킹에서 제외했습니다. 비활성으로 해석하지 않습니다.

- 전체 화합물 점수표: experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_full/gnina_compound_scores.csv
- 실행·점수 요약: 같은 폴더의 gnina_run_summary.json, gnina_score_summary.json
- 복구 분자 점수표: experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_recovered/gnina_compound_scores.csv

GNINA CNN_VS는 모델 예측 점수이며, 실험적으로 측정한 결합력이 아닙니다. 우선순위군 ADMET-AI 계산과 QSAR·GNINA·ADMET 통합 비교도 완료했습니다. 통합표의 상위 물질은 검토 대상이며 최종 후보는 아닙니다. 낮은 QSAR 점수 추가 패널 도킹을 마친 뒤 결과를 비교합니다.

## ADMET-AI 및 통합 결과

ADMET-AI 2.0.1(Chemprop 2.3.1, CPU)을 우선순위군 136,935개에 실행했습니다. 고유 구조 136,934개를 예측하고 중복 구조 결과를 모든 ChEMBL ID에 연결해 누락 없이 마쳤습니다(약 47분 25초). 수용해도 예측 `Solubility_AqSolDB`의 단위는 log10(mol/L)입니다. 후보 상대 비교에 사용하되 절대 탈락 기준으로 쓰지 않았습니다. 분류 점수 0.8 이상은 경고 검토 표식이며, 모든 ADMET 출력은 모델 예측입니다.

- QSAR·GNINA·ADMET 통합표: `03_screening_library/output/dpp4_integrated_priority_results.csv.gz`
- GNINA 점수 상위 100개 검토표: `03_screening_library/output/dpp4_top100_gnina_review.csv`
- 통합 요약: `03_screening_library/output/dpp4_integrated_screening_summary.json`
- 통합 그림: `03_screening_library/output/figures/dpp4_integrated_priority_results.png`
- 재현 스크립트: `03_screening_library/integrate_dpp4_screening_results.py`


## 후보 우선 검토

역할별 후보 풀은 우선순위군 6개와 저점수 확장군 4개로 총 10개입니다. 후속 보고서의 집중 비교 목록은 이 중 우선순위군 3개와 확장군 2개, 총 5개로 고정했습니다. 통합 합성 점수는 만들지 않았으며, QSAR·GNINA·ADMET과 구조 경고를 각기 따로 해석합니다.

- 검토표: `03_screening_library/output/dpp4_shortlist_review_10.csv`
- 구조 그림: `03_screening_library/output/figures/dpp4_shortlist_structures.png`
- 점수 비교 그림: `03_screening_library/output/figures/dpp4_shortlist_score_landscape.png`


## 도킹 포즈 및 ChEMBL 활성 기록 점검

- 후보 10개의 GNINA 최고 CNN_VS 포즈를 추출해 활성부위 잔기와의 최소 거리를 계산했고, ChEMBL 37에서 사람 DPP-4(CHEMBL284) 활성 데이터를 조회했습니다. 후보 모두 인간 DPP-4 활성 기록이 조회되지 않아, 이를 비활성으로 해석하지 않았습니다.
- 방법·해석·수치 표·참고자료는 [`POSE_REVIEW.md`](03_screening_library/POSE_REVIEW.md)에, 원시 결과는 `03_screening_library/output/dpp4_shortlist_pose_review.csv`, `03_screening_library/output/dpp4_shortlist_residue_contacts.csv`, `03_screening_library/output/dpp4_shortlist_chembl_activity_crosscheck.csv`에 있습니다.
- 접촉 히트맵: `03_screening_library/output/figures/dpp4_shortlist_pose_contact_heatmap.png`; 선정 포즈: `03_screening_library/output/dpp4_shortlist_best_poses.sdf`; 재현 코드: `03_screening_library/analyze_dpp4_shortlist_poses.py`.
- N/O/S 원자 사이 거리를 극성 접촉 참고로만 사용했고, 수소결합으로 확정하지 않았습니다. 도킹 자세는 예측 결과이므로 실험적 억제 증거가 아닙니다.


## QSAR 학습 중첩 및 후보 후속 우선순위

- 후보 10개의 학습 화합물 최대 Morgan Tanimoto 유사도를 구하고, 유사 활성 학습 화합물과 우선 후보를 역할별로 구분했습니다. 결과와 개별 해석은 [`03_screening_library/CANDIDATE_SELECTION.md`](03_screening_library/CANDIDATE_SELECTION.md)에 있습니다.
- 학습 3,920개 중 435개가 스크리닝 풀에 남았고(모두 학습 median pChEMBL <6), 그중 5개가 QSAR 우선순위 큐에 포함되어 GNINA·ADMET를 수행했습니다. 계산은 보존하고 학습 ID 비포함 후보 집계에서만 제외했습니다.
- 학습 ID 제외 스크리닝 풀은 1,813,148개, 반올림 QSAR 우선순위 큐는 136,930개입니다. 그중 GNINA 136,877개가 점수를 얻었고, 53개는 기술적 3D 생성 미복구 항목입니다. ADMET는 학습 ID 제외 큐 136,930개 전체 계산을 확인했습니다. 원시 우선순위 큐의 34개 반올림 경계 포함은 그대로 표시합니다.
- 내용은 예측 순위화의 수정이며, 최종 실험 활성을 선언하는 것이 아닙니다. QSAR의 내부 검증 MAE는 0.624 pChEMBL이지만, 이는 전체 ChEMBL 라이브러리에 대한 외부 검증이 아닙니다.
- 결과 파일: `03_screening_library/output/dpp4_qsar_applicability_and_leakage_audit.json`, `03_screening_library/output/dpp4_training_overlap_in_screening.csv`, `03_screening_library/output/dpp4_nontraining_qsar_priority_queue.csv.gz`, `03_screening_library/output/dpp4_review_sets_training_similarity.csv`, `03_screening_library/output/dpp4_shortlist_top5_qsar_training_neighbors.csv`, `03_screening_library/output/figures/dpp4_shortlist_training_similarity.png`; 재현 코드: `03_screening_library/audit_dpp4_qsar_applicability.py`.


- 최종 역할별 후보 CSV에 포즈 모드 일관성을 추가했습니다. CHEMBL1185114는 GNINA 3개 포즈 모두 Glu205/Glu206/Ser630에 근접했고, CHEMBL5013572는 대체 포즈 2개가 탑 포즈에서 10 Å 가량 벗어났습니다. 독립 실행 또는 실험 결합 안정성은 아닙니다. 세부사항은 [`03_screening_library/CANDIDATE_SELECTION.md`](CANDIDATE_SELECTION.md)를 참고하세요.
- 결과: `03_screening_library/output/dpp4_candidate_pose_robustness.csv`, `03_screening_library/output/dpp4_candidate_pose_modes.csv`, `03_screening_library/output/figures/dpp4_candidate_pose_robustness.png`; 재현 코드: `03_screening_library/analyze_dpp4_pose_robustness.py`.
