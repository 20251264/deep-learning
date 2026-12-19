# 보고서 작성 자료 안내

보고서 작성에 필요한 자료를 여기서 시작합니다. **먼저 읽을 문서는 아래 5개**이며, 나머지 계산 코드·원시 로그는 필요한 경우에만 확인합니다.

## 먼저 읽기

1. [`skill/report_instructions.md`](../skill/report_instructions.md) — 분량·문체·11pt·재현 조건
2. [`skill/project_brief.md`](../skill/project_brief.md) — 프로젝트 전체 경과와 확정된 수치
3. [`experiment/03_screening_library/METADATA.md`](../experiment/03_screening_library/METADATA.md) — 대규모 스크리닝 계산 조건
4. [`experiment/03_screening_library/CANDIDATE_SELECTION.md`](../experiment/03_screening_library/CANDIDATE_SELECTION.md) — 후보별 점수와 선정 근거
5. [`experiment/03_screening_library/POSE_REVIEW.md`](../experiment/03_screening_library/POSE_REVIEW.md) — 도킹 포즈와 ChEMBL 기록 확인 결과

## 보고서 그림으로 쓸 자료

`experiment/03_screening_library/output/figures/`에서 다음 그림을 우선 사용합니다.

| 보고서에서 답할 질문 | 그림 파일 |
|---|---|
| QSAR 모델의 내부 검증은 어땠나? | `dpp4_qsar_scaffold_cv.png` |
| 전체 스크리닝 풀의 QSAR 예측은 어떻게 분포하나? | `dpp4_full_library_qsar_scores.png` |
| 상위 후보들은 점수와 물성에서 어떻게 비교되나? | `dpp4_shortlist_score_landscape.png` |
| 후보들의 분자 구조는 어떻게 다른가? | `dpp4_shortlist_structures.png` |
| 후보 포즈가 바뀌어도 주요 잔기 주변에 남나? | `dpp4_candidate_pose_robustness.png` |

그림은 모두 넣지 말고, 핵심 결론을 가장 잘 뒷받침하는 3–5개만 선택합니다. 입력·통과·실패 수는 그림 대신 하나의 요약 표로 정리합니다.

## 필요할 때만 볼 결과표

- 후보 비교: `output/dpp4_candidate_followup_tiers.csv`
- 학습자료 중첩·적용 범위: `output/dpp4_qsar_applicability_and_leakage_audit.json`
- GNINA 포즈 민감도: `output/dpp4_candidate_pose_robustness.csv`
- 최종 통합 우선순위 결과: `output/dpp4_integrated_priority_results.csv.gz`
- 저 QSAR 점수 탐색 결과: `output/dpp4_low_qsar_expansion_summary.json`

CSV/GZIP 전체를 보고서에 싣지 않습니다. 후보별 필요한 행과 요약 수치만 읽고, 원자료와 문서 사이에 차이가 있으면 임의로 고치지 말고 표시합니다.

## 해석할 때 지킬 점

- QSAR·GNINA·ADMET는 계산 예측이며 실험 결과가 아닙니다.
- `CHEMBL1185114`는 우선 검토 후보이지 활성이나 약효가 확인된 물질이 아닙니다.
- 구조 생성 실패는 비활성 판정이 아닙니다. ChEMBL에 활성 기록이 조회되지 않아도 비활성을 뜻하지 않습니다.
- 포즈 3개 비교는 단일 GNINA 실행 안의 민감도 비교이지 독립 반복이나 결합 안정성 검증이 아닙니다.
- QSAR 학습자료 중첩과 34개 반올림 경계 포함은 후보 수 집계에서 구분합니다.

## 보고서 현재 상태

`DPP-4_가상스크리닝_진행보고서_2026-12-16.docx`는 구버전 중간 보고서입니다. 최신 보고서는 Solar Mini 4.5가 아래 프롬프트를 따라 새 파일로 작성합니다.
