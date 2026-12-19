# 보고서 작성 안내

OpenCode에서 `/report`를 실행하면 Solar Mini 4.5가 최종 보고서를 작성합니다. 이 폴더에는 새 최종 DOCX/PDF만 두고, 작성이 끝나면 이 안내 파일은 다시 읽지 않아도 됩니다.

## Solar가 읽을 자료

1. `skill/report_instructions.md` — 20페이지 이내, 본문 11pt, 간결한 문체
2. `skill/project_brief.md` — 프로젝트 경과와 확정 수치
3. `experiment/03_screening_library/METADATA.md` — 모델·계산 조건
4. `experiment/03_screening_library/CANDIDATE_SELECTION.md` — 후보 비교 및 역할
5. `experiment/03_screening_library/POSE_REVIEW.md` — 도킹 포즈와 활성 기록 확인

필요한 결과표: `output/dpp4_candidate_followup_tiers.csv`, `output/dpp4_qsar_applicability_and_leakage_audit.json`, `output/dpp4_candidate_pose_robustness.csv`.

보고서 그림은 `experiment/03_screening_library/output/figures/`에서 검증 그림, 전체 QSAR 분포, 후보 비교, 구조, 포즈 일관성 중 3–5개만 고릅니다. 나머지 원시 파일·로그·코드는 보고서에 필요할 때만 확인합니다.

## 보고서에 반영할 핵심

- 질병: 제2형 당뇨병. 타겟: DPP-4.
- ChEMBL 1,813,583개 구조에 QSAR를 적용했고, 우선순위군에 GNINA 도킹과 ADMET 예측을 수행했습니다. 전체 입력 수와 비훈련 후보 집계는 학습 중첩 감사 결과를 구분해 씁니다.
- `CHEMBL1185114`는 현재 우선 검토 후보입니다. 실험 활성이 확인된 물질로 표현하지 않습니다.
- 예측 점수는 실험 효능·안전성 증거가 아닙니다. 구조 생성 실패와 ChEMBL 활성 기록 미조회도 비활성 판정이 아닙니다.
- 세 포즈 비교는 한 GNINA 실행의 포즈 민감도 분석이지 독립 반복 검증이 아닙니다.

## 제출 형식

- Solar Mini 4.5 (`upstage/solar-mini-4-5`, variant `max`)로 작성
- 최대 20페이지, 본문 11pt 고정
- 새 파일명: `DPP-4_가상스크리닝_최종보고서_YYYY-MM-DD.docx` (가능하면 PDF도 생성)
- 실제 확인한 모델·실행 정보만 기재하고, 알 수 없는 값은 추측하지 않음
