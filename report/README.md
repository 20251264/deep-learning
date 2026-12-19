# 보고서

DPP-4 가상 스크리닝 프로젝트의 중간·최종 보고서를 저장합니다.

자료를 찾을 때는 먼저 [`REPORT_PACKAGE.md`](REPORT_PACKAGE.md)를 보세요. 보고서에 필요한 문서, 핵심 그림, 결과표만 모아 안내합니다.

## 현재 상태

`DPP-4_가상스크리닝_진행보고서_2026-12-16.docx`는 당시 진행 상황을 기록한 **구버전 중간 보고서**입니다. GNINA 전체 큐가 진행 중이라고 적혀 있어 현재 결과를 나타내지 않습니다. 최신 결과를 반영한 보고서를 Solar Mini 4.5로 다시 작성해야 합니다.

재작성할 때는 [`SOLAR_REPORT_REFRESH_PROMPT.md`](SOLAR_REPORT_REFRESH_PROMPT.md)를 OpenCode에 입력합니다. 새 DOCX/PDF를 검토하기 전까지 기존 파일은 이력 보존용으로 둡니다.

## 보고서 조건

- 최대 **20페이지**
- 본문 글자 크기 **11pt 고정**
- 실제 작성 모델을 보고서에 명시 (프로젝트 지침상 Solar Mini 4.5 `upstage/solar-mini-4-5`, variant `max`)
- 글은 압축하고 단계별 결과는 요약 표와 핵심 그림으로 표현
- 계산 예측과 실험 사실을 구분

## 재작성

1. OpenCode에서 `SOLAR_REPORT_REFRESH_PROMPT.md`의 내용을 실행합니다.
2. Solar가 `../skill/project_brief.md`, `../skill/report_instructions.md`, 지정된 산출물과 관련 `METADATA.md`를 읽게 합니다.
3. 새 보고서를 이 폴더에 새 이름으로 저장합니다. 기존 DOCX를 덮어쓰지 않습니다.
4. 페이지 수와 본문 11pt를 확인하고, 사용 모델 및 작성 환경 정보를 실제 조회값으로 기록합니다.
