# Solar 보고서 재작성 프롬프트

이 저장소의 최종 제출용 보고서를 작성해 주세요. 보고서 문장은 한국어로 쓰고 **Solar Mini 4.5 (`upstage/solar-mini-4-5`, variant `max`)**를 사용하세요. 먼저 `skill/report_instructions.md`와 `skill/project_brief.md`를 전부 읽고, 이어서 아래 지정 자료 및 각 실험의 `METADATA.md`를 확인한 뒤 작성합니다.

## 확인할 최신 자료

- `experiment/README.md`
- `experiment/03_screening_library/README.md`
- `experiment/03_screening_library/METADATA.md`
- `experiment/03_screening_library/CANDIDATE_SELECTION.md`
- `experiment/03_screening_library/POSE_REVIEW.md`
- `experiment/03_screening_library/output/dpp4_candidate_followup_tiers.csv`
- `experiment/03_screening_library/output/dpp4_qsar_applicability_and_leakage_audit.json`
- `experiment/03_screening_library/output/dpp4_candidate_pose_robustness.csv`
- 후보 선정·포즈 분석·QSAR 적용성 감사에 인용된 나머지 요약표와 그림

`report/DPP-4_가상스크리닝_진행보고서_2026-12-16.docx`는 오래된 중간 보고서입니다. 최신 사실의 근거로 사용하지 말고, 최신 `project_brief.md`와 실험 산출물을 기준으로 새 보고서를 작성합니다. 수치가 서로 맞지 않으면 임의로 맞추지 말고 해당 내용을 짧게 “확인 필요”로 표시합니다.

## 보고서 목표와 형식

- 보고서 본문은 **20페이지 이내**, 본문 글꼴 크기는 전부 **11pt**로 고정합니다.
- 길게 설명하지 말고, 한 장짜리 흐름 요약, 단계별 입력·통과·실패 수 표, 핵심 그림 및 후보 비교표로 결과를 압축합니다. 같은 수치를 본문·표·그림에서 반복하지 않습니다.
- 질병 및 DPP-4 타겟 선정 이유, 각 계산 모델·선정 이유, 데이터 범위와 필터 기준, 최종 우선 후보 구조와 예측값, 한계 및 재현 방법을 포함합니다.
- 각 단계에 “왜 수행했는지, 실제로 얻은 것이 무엇인지, 다음 결정에 어떻게 쓰였는지”를 짧게 설명합니다.
- 화합물 구조 그림은 최종적으로 비교하는 소수 후보만 포함하고, 후보 ID를 함께 표시합니다.
- 결과 파일이 뒷받침하지 않는 값을 만들지 않습니다. QSAR, GNINA, ADMET는 모델 예측입니다. 계산 결과를 실험 효능·안전성으로 표현하지 않습니다.

## 반드시 지킬 해석

- ChEMBL의 1,813,583개 구조에 대한 QSAR 점수화와, 그중 QSAR 우선순위군의 GNINA 및 ADMET 계산 범위를 구분합니다. 학습 자료 ID가 겹치는 화합물은 별도 감사 결과에 따라 비훈련 후보 집계와 구분합니다.
- QSAR 학습 ID 중첩 감사, 34개 반올림 경계 포함, 53개 미복구 3D 실패, 저 QSAR 탐색 패널의 목적을 짧게 공개합니다. 구조 생성 실패는 비활성이 아닙니다.
- QSAR 학습은 제한된 공개 활성 자료에 기반한 내부 골격 분할 평가입니다. 예측값은 외부 검증 성능이나 실제 활성의 보증이 아닙니다.
- 후보는 역할별 우선순위로 제시합니다. `CHEMBL1185114`는 현재 주 우선 검토 후보로 설명할 수 있지만, “검증된 약물 후보” 또는 “활성 확인”이라고 부르지 않습니다. 다른 후보도 후보표에 기록된 역할·경고와 함께 설명합니다.
- 포즈 모드 분석은 한 GNINA 실행에서 반환된 3개 모드의 민감도 비교입니다. 독립 반복 실행, 결합 안정성 또는 실험 결합 증거가 아닙니다. 구조 대칭 원자 재매핑이 없는 RMSD라는 제한을 필요 시 각주에 간단히 씁니다.
- 후보 모두에 대한 ChEMBL 사람 DPP-4 활성 기록 미조회는 “데이터베이스에서 미조회”로 표현하며 비활성 판정으로 해석하지 않습니다.
- ADMET 경고는 추가 검토 표시이며 실험적 독성/안전성 결론이 아닙니다.

## 재현 및 저장

OpenCode의 연결된 세션 정보에서 실제 모델, variant/reasoning effort, 컨텍스트 한도 및 작성 시점 사용량/컴팩션 상태를 조회할 수 있으면 실제 값만 기록합니다. 조회할 수 없는 값은 만들지 말고 “확인 불가”라고 씁니다. 모델 이름은 실제 실행 정보와 일치시킵니다.

새 DOCX를 `report/DPP-4_가상스크리닝_최종보고서_YYYY-MM-DD.docx`로 저장하고 가능하면 PDF도 같은 이름으로 함께 만듭니다. 기존 중간 보고서는 덮어쓰지 않습니다. 작성 후 20페이지 이하인지, 본문 전체가 11pt인지, 표·그림·후보 수치가 원자료와 일치하는지 확인합니다. 마지막에 생성한 파일명, 페이지 수, 본문 글꼴 크기, 실제 사용 모델을 간단히 보고합니다.
