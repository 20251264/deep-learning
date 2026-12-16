# 보고서

DPP-4 가상 스크리닝 프로젝트의 보고서를 저장하는 폴더입니다.

## 현재 상태

**진행 보고서(중간)가 생성되어 있습니다:** `DPP-4_가상스크리닝_진행보고서_2026-12-16.docx`

최종 후보 선정, ADMET/물성 최종 필터, 실험적 검증은 아직 끝나지 않았으므로 이 보고서는 중간 보고서입니다. 전체 GNINA 점수 취합과 최종 순위는 진행 중입니다.

## 저장할 것

- 중간 진행 보고서 **DOCX 또는 PDF** 파일
- 이후 최종 보고서 **DOCX 또는 PDF** 파일 (최종 후보/순위 확정 후)

## 보고서 조건

- 최대 **20페이지**
- 본문 글자 크기 **11pt 고정**
- 보고서 작성 모델은 **Solar Mini 4.5 (`upstage/solar-mini-4-5`, variant `max` / `reasoningEffort: max`)** 로 고정
- 작성 전 `/api/model/default`와 `/api/session/{sessionID}/context/usage`로 모델/variant/컨텍스트/컴팩션 상태를 확인하고, 실제 값을 보고서에 기록
- 결과와 예측을 구분하고, 실제로 수행한 계산만 보고

## 재현 방법

1. `/report` 커맨드 또는 `opencode run --model upstage/solar-mini-4-5#max ...`로 실행합니다.
2. `../skill/project_brief.md`와 `../experiment/`의 실제 결과를 준비합니다.
3. `../skill/report_instructions.md`의 지침에 따라 보고서를 작성합니다.
4. 문체나 구성을 바꾸고 싶으면 보고서를 직접 고치지 말고 **지침을 수정한 뒤 다시 생성**합니다.
