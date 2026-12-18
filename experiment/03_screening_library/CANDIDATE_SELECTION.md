# DPP-4 후보 추가 우선순위 및 QSAR 적용 범위 점검

## 해석 원칙

후보 점수를 하나로 합산하지 않고, 이후 실험에 우선 투입할 후보와 새 골격 탐색 후보를 역할별로 분류했습니다. Morgan radius 2 / 2048-bit 피거프린트 Tanimoto 최대값은 학습 자료와의 구조 유사도이며, 확률적 신뢰도나 합격 기준이 아닙니다.

| 후보 역할 | ChEMBL ID | QSAR | CNN_VS | 최대 유사도 | 가장 가까운 학습 ID (pChEMBL) | ADMET 검토 | 구조 경고 | 해석 |
|---|---|---:|---:|---:|---|---:|---:|---|
| 주 검증 우선후보 | CHEMBL1185114 | 7.51 | 8.21 | 0.850 | CHEMBL390080 (8.22) | 0 | 1 | QSAR·GNINA 점수가 모두 높고, 학습 유사도 0.85; ADMET 검토 점수 0개. BRENK 구조 경고 1개는 수동 확인. |
| 유사 활성 자료 근거가 강한 대안 | CHEMBL1739445 | 7.49 | 8.16 | 0.984 | CHEMBL1683990 (7.57) | 1 | 1 | 학습 활성 물질과 유사도 0.984; 두 모델 점수 상위권. DILI 예측 검토 플래그 1개로 주의. |
| 새 골격 탐색 후보 | CHEMBL1649911 | 7.20 | 8.10 | 0.319 | CHEMBL398661 (6.55) | 0 | 0 | 두 모델 점수 상위권, ADMET 검토 플래와 구조 경고는 0개. 학습 유사도 0.319로 낮아 QSAR 외삽 불확실성이 큼. |
| QSAR 저점수 영역 GNINA 상승 후보 | CHEMBL4781268 | 6.09 | 7.63 | 0.276 | CHEMBL386326 (6.65) | 1 | 0 | QSAR 7 미만이나 GNINA 7.63으로 우선순위군 CNN_VS 95백분위를 넘음. 학습 유사도 0.276, DILI 플래그 1개, 예측 용해도는 낮은 편. |
| 저점수 패널 특성 중심 대안 | CHEMBL5013572 | 6.32 | 6.58 | 0.311 | CHEMBL3310988 (4.46) | 0 | 0 | QED 0.872, ADMET 검토 플래와 구조 경고 0개. 다만 QSAR 6.32, GNINA 6.58이므로 후보 활성 신호는 다른 상위 후보보다 약함. |

## 학습 자료 겹침 감사

QSAR 학습 3,920개 중 435개가 스크리닝 풀에 남아 있었고, 모두 학습 화합물 측정 median pChEMBL <6이었습니다. 그중 5개가 반올림된 QSAR 점수 기준 우선순위군에 포함되어 GNINA·ADMET 계산까지 수행했습니다. 이들의 다섯 계산은 원시 결과에 보존하되 학습 ID 비포함 후보 수에서는 제외했습니다. pChEMBL<6을 비활성으로 분류한 것은 아닙니다.

| 범위 | 원시 수 | 학습 ID 제외 후 |
|---|---:|---:|
| 필터 통과 스크리닝 풀 | 1,813,583 | 1,813,148 |
| 반올림 점수 QSAR ≥7 우선순위 큐 | 136,935 | 136,930 |
| 우선순위 GNINA 점수 완료 | 136,882 | 136,877 |
| 우선순위 ADMET 계산 | 136,935 | 136,930 |

학습 ID를 제외한 큐의 53개 GNINA 미점수는 이전에 확인한 3D 구조 생성 미복구 항목이며, ADMET는 136,930개 전체에 준비되었습니다. 원시 큐와 계산 결과를 지우거나 재계산하지 않고 학습 ID 비포함 후보 표에서만 학습 ID를 분리했습니다.

## 선정 후보의 QSAR 적용 범위

검토 후보 10개 중 5개는 학습 자료와 Morgan Tanimoto 0.85 이상의 유사도를 갖고, 5개는 0.32 이하였습니다. 저유사 후보는 QSAR 학습 분포에서 멀어 예측이 외삽일 가능성이 있어 점수를 더 조심스럽게 해석합니다. 이 유사도에 확정적 합격 기준은 적용하지 않았습니다. 5개의 학습 유사도가 높다고 활성이 확정되는 것도 아닙니다.

## 저장 파일

- 역할별 후보 표: `output/dpp4_candidate_followup_tiers.csv`
- 후보별 유사도: `output/dpp4_review_sets_training_similarity.csv`; 상위 5개 학습 이웃: `output/dpp4_shortlist_top5_qsar_training_neighbors.csv`
- 학습 중첩 항목: `output/dpp4_training_overlap_in_screening.csv`; 학습 ID 제외 우선순위 큐: `output/dpp4_nontraining_qsar_priority_queue.csv.gz`
- 수치 요약: `output/dpp4_qsar_applicability_and_leakage_audit.json`; 그림: `output/figures/dpp4_shortlist_training_similarity.png`
- 재현 코드: `audit_dpp4_qsar_applicability.py`

## GNINA 세 포즈 모드 일관성 비교

후보별 GNINA 출력 3개 포즈의 CNN_VS 점수, 탑 포즈 대비 헤비 원자 RMSD, Glu205/Glu206/Ser630 까지의 최소 거리를 나란히 비교했습니다. RMSD는 수용체 좌표계에서 원자 배열을 맞춘 상태로 계산했고, 대칭 원자 매핑을 최적화하지 않았습니다. 이들은 한 번의 GNINA 실행에서 반환된 모드 비교이며, 독립 실행 반복이나 결합 안정성 검증은 아닙니다.

- CHEMBL1185114는 최고점수와 2위 점수 차이가 0.21이고, 대체 포즈 2개는 탑 포즈에서 2.57/2.88 Å 차이가 났으며, 세 포즈 모두 Glu205/Glu206/Ser630을 4 Å 이내에 포함했습니다. 이 반복 포즈 근거로 인해 주 검증 우선순위를 유지합니다.
- CHEMBL1649911, CHEMBL1739445, CHEMBL4781268도 세 포즈 모두 Glu205/Glu206/Ser630에 근접한 영역에 놓였습니다.
- CHEMBL5013572는 두 대체 포즈가 탑 포즈와 10.03/10.12 Å 떨어져 있고 Glu205/Glu206 4 Å 이내인 포즈는 1/3개였습니다. 물리화학 성질과 ADMET 플래그는 양호하지만, 도킹 포즈 일관성은 낮은 후속 후보로 남깁니다.

수치 표: `output/dpp4_candidate_pose_robustness.csv`; 포즈별 세부: `output/dpp4_candidate_pose_modes.csv`; 그림: `output/figures/dpp4_candidate_pose_robustness.png`; 재현 코드: `analyze_dpp4_pose_robustness.py`. 역할별 후보 CSV에 포즈 점수 간격, RMSD, 주요 잔기 거리 요약을 추가했습니다.
