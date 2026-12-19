# DPP-4 프로젝트 단일 보고서 스킬

이 파일은 Solar Mini 4.5가 보고서를 작성할 때 읽을 **유일한 안내 문서**입니다. 아래에 프로젝트 브리프와 보고서 지침을 통합했습니다. `/report`를 실행하면 이 파일만 지침으로 읽고, 보고서에 필요한 표·그림만 아래 “보고서용 결과 파일”에서 불러오세요. 다른 안내문·코드·로그를 일괄해서 읽지 마세요.

## 보고서용 결과 파일

후보/요약 데이터는 필요한 행과 집계만 사용하고, 대용량 원자료를 본문에 복사하지 마세요.

- 후보 비교표: `experiment/03_screening_library/output/dpp4_candidate_followup_tiers.csv`
- QSAR 적용 범위 및 학습 중첩 감사: `experiment/03_screening_library/output/dpp4_qsar_applicability_and_leakage_audit.json`
- GNINA 후보 포즈 민감도: `experiment/03_screening_library/output/dpp4_candidate_pose_robustness.csv`
- 통합 우선순위 결과: `experiment/03_screening_library/output/dpp4_integrated_priority_results.csv.gz`
- QSAR 교차검증 그림: `experiment/03_screening_library/output/figures/dpp4_qsar_scaffold_cv.png`
- 전체 QSAR 점수 분포: `experiment/03_screening_library/output/figures/dpp4_full_library_qsar_scores.png`
- 후보 비교/분포: `experiment/03_screening_library/output/figures/dpp4_shortlist_score_landscape.png`
- 후보 분자 구조: `experiment/03_screening_library/output/figures/dpp4_shortlist_structures.png`
- 포즈 일관성: `experiment/03_screening_library/output/figures/dpp4_candidate_pose_robustness.png`

이 중 핵심을 뒷받침하는 그림 3–5개만 골라 사용합니다. 보고서의 입력 수와 통과·실패 수는 아래 통합 프로젝트 브리프와 해당 요약표를 대조합니다. 불일치가 있으면 수치를 임의로 맞추지 말고 해당 항목만 확인 필요로 표시합니다.

## 출력 규칙

- 결과물은 `report/` 안에 **최종 DOCX 하나만** 저장합니다. 새 최종 보고서를 만들 때 다른 파일을 추가하지 말고 기존 보고서를 새 파일로 대체합니다.
- 최대 20페이지, 본문 글자 크기 11pt 고정. PDF를 별도로 만들지 않습니다.
- Solar Mini 4.5로 작성합니다. 보고서에는 작성 모델명만 한 줄로 표시하고, variant, 토큰 수, 컨텍스트 사용량, 컴팩션 상태, 실행 명령, 작성 당시 실행 조건은 넣지 않습니다. 실험에 사용한 QSAR·GNINA·ADMET 모델명과 계산 설정은 재현성을 위해 포함합니다.
- 한국어로 간결하게 씁니다. 긴 배경 설명 대신 흐름도, 핵심 표, 그림을 사용합니다. 같은 수치를 반복하지 않습니다.
- 첫 요약은 줄글 나열을 금지합니다. 한눈에 보이는 프로젝트 흐름(입력 → 단계별 모델 → 결과), 핵심 수치 카드 3–5개, 주 우선 후보와 한계 요약으로 구성하고, 설명은 각 시각 요소 아래 한두 문장으로 제한합니다.
- 질병·타겟 선정 근거, 모델과 선택 이유, 입력/통과/실패 규모, 후보 구조와 역할별 우선순위, 탐색 범위 확장, 한계, 재현 정보, **결론**을 포함합니다.
- QSAR·GNINA·ADMET 값은 예측입니다. 실험 효능·독성·임상 효과로 표현하지 않습니다. 구조 생성 실패나 ChEMBL 기록 미조회는 비활성이 아닙니다.
- `CHEMBL1185114`는 계산상 우선 검토 후보이며, 활성 또는 약효가 확인된 물질로 표현하지 않습니다.
- 포즈 3개 비교는 한 GNINA 실행 내 반환 자세의 민감도 비교입니다. 독립 반복, 결합 안정성, 실험 증거가 아닙니다.
- 마지막에는 **결론** 제목을 두고 3가지로 마무리합니다: 이번 계산에서 확인한 핵심 결과, 주 우선 검토 후보의 근거와 불확실성, 다음에 필요한 확인 단계. 새 결과를 덧붙이지 않습니다.
- 요약 페이지는 `목표·타겟`, `수행 흐름`, `핵심 결과`, `주 우선 후보`, `한계`를 구분된 짧은 블록으로 배치합니다. 각 블록을 문단으로 길게 풀어 쓰지 않습니다.

## 가독성 및 페이지 배치 필수 점검

- 표와 그림은 페이지에서 읽을 수 있는 크기로 배치합니다. 그림·그래프는 본문 폭의 대부분을 사용하고(일반적으로 15 cm 이상), 축·범례·주석은 화면 확대 없이 읽히도록 합니다. 그림을 작은 썸네일처럼 배치하지 않습니다.
- 표 글자를 줄여 억지로 한 페이지 폭에 맞추지 않습니다. 표 너비는 본문 영역 안에 맞추고, 열이 많으면 열을 줄이거나 표를 나눕니다. 필요한 경우 그 표가 있는 페이지만 가로 방향으로 설정합니다.
- 표의 머리글 행은 페이지가 넘어갈 때 반복하고, 한 데이터 행이 페이지 중간에서 잘리지 않도록 설정합니다. 셀 내용, 열 제목, 테두리, 그림, 캡션이 페이지 경계나 여백 밖으로 잘리지 않았는지 확인합니다.
- 요약 표는 핵심 열만 남깁니다. 후보 비교표는 ID, 역할, QSAR, GNINA, 주요 ADMET/구조 경고, 해석을 포함하되 페이지에 맞지 않으면 후보를 역할별 소표로 나눕니다.
- 표·그림의 크기를 줄여 페이지 수를 맞추지 않습니다. 불필요한 설명과 중복 자료를 먼저 줄이고, 최대 20페이지와 본문 11pt를 지킵니다.
- 표 안의 본문 글씨도 가능한 11pt로 유지하고, 캡션은 읽기 쉬운 크기(최소 9pt)를 사용합니다. 표를 한 페이지에 억지로 우겨 넣지 말고 필요한 경우 이어지는 페이지로 자연스럽게 나눕니다.
- DOCX를 저장한 뒤 페이지별 렌더링 또는 인쇄 미리보기를 열어 요약, 표, 그래프, 결론을 확인합니다. 잘림·겹침·너무 작은 글자가 하나라도 있으면 레이아웃을 고쳐 다시 저장합니다.

## Solar 작성 시 확인

OpenCode의 `/report` 명령으로 이 스킬을 읽은 뒤, 위에 나열한 결과표와 그림 파일만 열어 결과를 대조합니다. 보고서 폴더에 결과 DOCX 한 개만 두고, 완료 후 파일명·페이지 수·본문 글꼴 크기를 응답에 알려주세요.

---

아래는 기존 프로젝트 브리프와 작성 지침을 통합한 내용입니다. 상단 출력 규칙과 함께 적용합니다.

**시점이 다른 기록이 충돌하면 최신 결과를 우선합니다.** 초기 계획/상태를 적은 4절과 날짜가 붙은 과거 절은 당시 기록입니다. 현재 완료 현황은 13–15절 및 그 뒤의 후보 선정, 포즈 검토, 학습자료 중첩 감사 내용을 기준으로 씁니다. 과거 계획을 현재 미완료 작업으로 다시 표시하지 않습니다.


---

# 프로젝트 개요 (Project Brief)

> 이 문서는 프로젝트에서 **현재까지 확정된 내용만** 정리한 것입니다.
> 확정되지 않은 항목은 "미확정"으로 명시하며, 확정되는 대로 이 문서를 갱신합니다.

## 1. 프로젝트 주제

제2형 당뇨병 관련 단백질 **DPP-4(DPP4/CD26)** 를 대상으로 한 **가상 스크리닝(virtual screening)**.

## 2. 타겟 선정 근거

- 대상 질병: **제2형 당뇨병**
- 타겟 단백질: **DPP-4** (유전자명 `DPP4`, `CD26`이라고도 불림)
- DPP-4는 인크레틴 호르몬의 분해와 관련된 효소이며, DPP-4 억제는 제2형 당뇨병 치료 전략으로 사용되어 왔다.
- 사람 DPP-4와 소분자 억제제가 결합한 구조가 공개되어 있어 **구조 기반 스크리닝**에 활용할 수 있다.
  - 비교 검토한 PDB 구조: **2IIT**, **2FJP**, **2ONC**
  - 비교 검토 결과, **2IIT Chain A**를 최종 구조로 선정했다(선정 근거와 구조 파일 검토는 아래 2-1절, 2-2절 및 4절 참고).
  - 2IIT Chain A와 공결정 리간드 872로 GNINA v1.3.3 재도킹 및 ChEMBL 양성 대조군 파일럿을 수행했다. 재현 입력·명령·결과는 `experiment/01_structure_validation/`과 `experiment/02_chembl_pilot/`에 기록했다.

### 근거 자료 (RCSB PDB 공식 페이지)

- 2IIT: https://www.rcsb.org/structure/2IIT
- 2FJP: https://www.rcsb.org/structure/2FJP
- 2ONC: https://www.rcsb.org/structure/2ONC

### 2-1. PDB 구조 비교 결과 (RCSB PDB 공식 기록 기준)

> 아래 표는 위 RCSB PDB 공식 페이지 기록을 바탕으로 정리한 것이며, 공식 페이지에 없는 항목이나 실제 파일 확인이 필요한 항목은 **확인 필요** 또는 **추가 확인 필요**로 표기한다.
> 논문 초록에 보고된 IC50 값은 해당 문헌의 실험 보고값일 뿐이며, **임상 효과나 본 프로젝트의 가상 스크리닝 예측 결과가 아니다.**

| 항목 | 2IIT | 2FJP | 2ONC |
| --- | --- | --- | --- |
| 출처 링크 | [RCSB 2IIT](https://www.rcsb.org/structure/2IIT) | [RCSB 2FJP](https://www.rcsb.org/structure/2FJP) | [RCSB 2ONC](https://www.rcsb.org/structure/2ONC) |
| 생물종 / 발현계 | 사람 DPP-4 / 곤충 세포 발현 | 사람 DPP-4 / 곤충 세포 발현 | 사람 DPP-4 / 곤충 세포 발현 |
| 실험 방법 / 해상도 | X선 결정 구조 / **2.35 Å** (`R-work 0.188`, `R-free 0.228`) | X선 결정 구조 / **2.40 Å** | X선 결정 구조 / **2.55 Å** (`R-work 0.195`, `R-free 0.254`) |
| 변이(Mutation) | `SEQADV` 기준 N-말단 `SER39→THR39` 공학 변이 1개(Chain A/B) | RCSB 기록상 변이 **1개** | 내부 서열 변이 없음 (`36–40` 발현 태그만 존재) |
| 결합 리간드 | `872` (Chain A `9001`, Chain B `9002`, 각 28원자) | 억제제 결합 구조 | `SY1` 알로글립틴 (Chain A–D 각 `800` 활성 부위, `801` 보조 부위, 각 27원자) |
| 연결 논문 초록 보고값 | 억제제 IC50 **2.6 nM** *(문헌 보고값, 본 프로젝트 계산값 아님)* | 억제제 IC50 **6.3 nM** *(문헌 보고값, 본 프로젝트 계산값 아님)* | 확인 필요 *(알려진 리간드 알로글립틴 결합)* |
| 체인 / 리간드 처리 방법 | **확인 완료 (2-2절 참고)** — 실제 도킹 전 수소/전하 처리는 추가 확인 필요 | 추가 확인 필요 | **확인 완료 (2-2절 참고)** — `800`/`801` 구분 필수 |

### 2-2. 2ONC vs 2IIT 실제 구조 파일 상세 검토 및 최종 구조 추천

`experiment/structures/2ONC.pdb`와 `experiment/structures/2IIT.pdb`를 직접 파싱해 확인한 결과는 다음과 같다.

1. **단백질 체인 및 결합 리간드**
   - **2IIT**: 단백질 체인 **A, B** (각 728개 잔기, `39..766`). 체인당 활성 부위 억제제 **`872`** 1분자씩 결합(`Chain A: 9001`, `Chain B: 9002`, 28원자).
   - **2ONC**: 단백질 체인 **A, B, C, D** (각 722–728개 잔기, `36/40..766`). 체인당 알로글립틴(**`SY1`**)이 **2개씩** 존재하며, **`800`** 번이 정식 활성 부위에, **`801`** 번이 표면 보조 부위에 결합함.
2. **리간드 결합 체인 및 결합 부위 주변 잔기 (리간드 중원자 기준 4.5 Å 이내)**
   - **2IIT (`872`, Chain A `9001` / Chain B `9002`)**: `ARG125, GLU205, GLU206, SER209, PHE357, TYR547, SER630, TYR631, VAL656, TRP659, TYR662, TYR666, ASN710, VAL711, HIS740` (촉매 잔기 `SER630`, `HIS740` 및 `GLU205/GLU206` 포함).
   - **2ONC (`SY1 800`, Chain A–D 활성 부위)**: `ARG125, GLU205, GLU206, PHE357, TYR547, TRP629, SER630, TYR631, VAL656, TRP659, TYR662, TYR666, ASN710, VAL711, HIS740`. (`SY1 801`은 `GLN123, TRP124, GLU191, ASP192, TYR238, PHE240, LYS250, THR251, VAL252, ARG253, VAL254` 등 표면 부위에 위치).
3. **결손 잔기 및 구조 품질 (`REMARK 465` / `REMARK 470` / `REMARK 3`)**
   - **2IIT**: `REMARK 465` 결손 잔기 **0개**, `REMARK 470` 결손 원자 **0개**로 `39..766` 전 구간이 완전하게 모델링되어 있음. 해상도 **2.35 Å**, `R-work 0.188`, `R-free 0.228`. 유일한 공학 변이(`SER39→THR39`)는 N-말단 끝에 있어 활성 부위와 무관함.
   - **2ONC**: `REMARK 470` 결손 원자는 없으나 `REMARK 465` 결손 잔기가 체인당 3–9개 존재함(Chain A: 7개 `36–39, 72–74`, Chain B: 3개 `72–74`, Chain C: 8개 `36–39, 72–73, 392–393`, Chain D: 9개 `36–39, 72–74, 391–392`). 활성 부위 내부 결손은 아니나 해상도(**2.55 Å**)와 `R-free`(**0.254**)가 2IIT보다 낮음.
4. **비단백질 성분 (당사슬, 물 분자, 이온) 및 수용체 준비 시 검토 사항**
   - **2IIT**: 물 분자(`HOH`, Chain A 385개 / B 375개), 당사슬(`NAG`, `NDG` — Chain A/B 및 C–K), 나트륨 이온(`NA`, Chain A 1개).
   - **2ONC**: 물 분자(`HOH`, Chain A 227 / B 213 / C 219 / D 97), 당사슬(`NAG` — Chain A–D 및 E–I), 이온 없음.
   - **준비 시 검토 사항**: GNINA 기본 수용체 입력 시 다른 체인, `HOH`, 당사슬(`NAG`/`NDG`), `NA` 이온 및 공결정 리간드는 제거하되, **원래 리간드 좌표(`872 9001` 등)는 별도 파일로 보존**해 박스 정의 및 재도킹(re-docking) 검증 기준으로 사용한다. 결합 부위 내 물 분자 매개 상호작용 여부 및 `GLU205/GLU206`, `HIS740`의 수소/전하 상태(protonation) 처리는 도킹 실행 전 **추가 확인 필요**.
5. **최종 구조 추천: `2IIT` (Chain A + `872 9001` 기준 결합 부위)**
   - **선택 근거**: ① 비교 구조 중 가장 높은 해상도(**2.35 Å**)와 더 우수한 정밀화 지표(`R-free 0.228`), ② 활성 부위는 물론 `39..766` 전 구간에서 **결손 잔기·결손 원자가 0개**, ③ 체인당 활성 부위 리간드(`872`)가 **단일 위치**에만 결합해 있어 GNINA `--autobox_ligand` 설정 시 모호함이 없음(2ONC는 `800`/`801` 두 위치 존재).
   - **GNINA 입력 제안**: `2IIT.pdb`에서 **Chain A** 단백질 원자만 추출해 수용체(`receptor`)로 사용하고, Chain A의 **`872` (잔기 번호 `9001`)**를 별도 추출해 결합 부위 정의(`--autobox_ligand`) 및 재도킹 검증 기준으로 활용한다.
   - **남은 한계**: N-말단 `SER39→THR39` 공학 변이가 존재하며(단, 활성 부위와 무관), `2ONC`의 알로글립틴(승인 약물)과 달리 `872`는 논문 보고 억제제이다. 또한 수용체 수소화/전하 설정과 재도킹 RMSD 검증은 아직 수행하지 않았으므로 후속 단계에서 확인이 필요하다(`2ONC.pdb`는 필요 시 야생형/알로글립틴 교차 검증용으로 `experiment/structures/`에 함께 보관).

## 3. 프로젝트 목표

공개 화합물 데이터베이스에서 화합물을 선별하고, 다음 정보를 **단계적으로** 활용하여 **계산상 우선순위가 높은 후보**를 찾는 것.

1. 단백질 결합 예측
2. 물리화학적 성질
3. ADMET 예측

여기서 말하는 "후보"는 어디까지나 **계산 결과상 우선순위가 높은 화합물**을 뜻한다.

## 4. 확정 / 미확정 현황

| 항목 | 상태 | 비고 |
| --- | --- | --- |
| 대상 질병 (제2형 당뇨병) | **확정** | |
| 타겟 단백질 (DPP-4 / `DPP4`, CD26) | **확정** | |
| 사용할 PDB 구조 | **확정 (`2IIT`, Chain A)** | 2ONC vs 2IIT 실제 구조 파일 검토 후 `2IIT` 선정 (해상도 2.35 Å, 결손 잔기·원자 0개, 단일 활성 부위 리간드 `872 9001`). `2ONC`는 야생형/알로글립틴 교차 참고용 보관 |
| 화합물 데이터 범위 / 출처 | **전체 구조 기반 후보 풀 구성 완료** | ChEMBL 37 구조 레코드 2,897,819개를 순회해 1,813,583개 저비용 필터 통과. 상세 조건과 한계는 `experiment/03_screening_library/METADATA.md` |
| 사용할 모델 (도킹·예측·ADMET 등) | **확정·실행 완료** | QSAR: Morgan 지문 + Random Forest; 도킹: GNINA v1.3.3; ADMET: ADMET-AI 2.0.1. 상세 검증과 한계는 아래 10, 13–15절 |
| 필터 기준 및 우선순위 | **확정·실행 완료** | 전체 풀에 QSAR 적용 후 저장 점수 ≥7을 우선순위 큐로 사용. ADMET 경고는 자동 탈락 기준이 아닌 검토 표식. 저 QSAR 영역에서 900개 탐색 패널도 별도 실행 |
| 계산 범위와 완료 상태 | **계획한 단계별 범위 완료** | QSAR는 초기 후보 풀 1,813,583개 전체. GNINA·ADMET는 QSAR 우선순위군 136,935개 및 저점수 탐색 패널 900개. 우선순위군 GNINA 53개와 저점수 패널 3개는 3D 생성 미복구 |
| 계산상 우선 후보 | **선정 완료** | 역할별 10개를 정리했고 CHEMBL1185114를 주 우선 검토 후보로 제시 |

> 기존 ChEMBL 스크리닝과 REINVENT 구조 생성·후속 계산을 완료했습니다. QSAR 저점수 영역 전체 1,676,648개를 GNINA·ADMET에 넣은 것은 아니며, 900개 표본으로 추가 탐색했습니다. REINVENT 생성물은 2,494개이며, 동일 필터 통과 비동일 구조 1,751개 중 ADMET 1,751개, GNINA 1,745개를 계산했습니다. 나머지 6개는 3D 구조 미복구로 도킹 점수가 없습니다. REINVENT 결과 요약·표·그림은 `experiment/04_reinvent/METADATA.md` 및 해당 `output/` 파일을 확인합니다.

## 4-1. 첫 스크리닝 목록 (2026-12-15)

- 실행 점검에 쓴 기존 24개 화합물은 알려진 활성 양성 대조군이므로 신규 후보 탐색 집합과 분리했다.
- ChEMBL 37의 Rule-of-Five 위반 0, 분자량 200–500 Da, ALogP -1–5 조건에 해당하는 1,900,226개에서 6,000개 사전 표본을 구성했다. 구조 필터 및 강한 DPP-4 활성 기록 제외 후 4,823개를 남기고 Morgan 지문 MaxMin으로 1,000개를 선택했다.
- 후보 ID 목록, SDF 구조, 원자료, 조회·선정 스크립트와 수량 요약은 `experiment/03_screening_library/`에 보관했다.
- 알려진 강한 DPP-4 활성 기록과 겹치지 않는다는 것은 **실험적으로 비활성이라는 뜻이 아니다.** 이 단계에서는 도킹·물성·ADMET 예측이나 최종 후보 선정이 이뤄지지 않았다.
- 표본 구성의 상세 기준, 제외 사유, 재현 방법과 한계는 `experiment/03_screening_library/METADATA.md`를 따른다.

## 4-2. ChEMBL 전체 구조 기반 후보 풀 및 처리량 (2026-12-15)

- ChEMBL 37 공식 구조 자료의 SMILES 레코드 2,897,819개를 모두 처리했다. 1,813,583개가 RDKit 기반 분자량·logP·Rule-of-Five와 단일 성분·중원자 수·전하·원소 필터를 통과했다.
- 전체 후보표는 `experiment/03_screening_library/output/chembl37_full_catalog_prefiltered_candidates.csv.gz`에 저장했다. 원자료는 공식 ChEMBL 다운로드 파일이며 체크섬·재현 절차는 실험 메타데이터에 기록했다.
- DPP-4 억제제 중 니트릴-Ser630 가역 공유결합 계열이 알려져 있어, 전체 필터에서는 니트릴 등 반응성 작용기를 일괄 제거하지 않고 표지만 저장했다. 초기 1,000개 목록은 작용기 제외가 포함된 부분집합이므로 전체 후보 풀을 대표하지 않는다.
- 동일한 100개 후보로 GNINA 설정을 비교했다. `exhaustiveness=4`, 자세 3개, 10개 병렬 작업에서 137초가 걸렸고 전체 후보 단순 환산은 약 29일이다. 해당 설정의 기준 리간드 재도킹 최고 RMSD는 0.868 Å였으며, 기본 설정 점수 순위와의 Spearman 상관은 0.859였다.
- 이 환산은 처리량 참고치일 뿐이며 전체 GNINA 실행이나 스크리닝 성능 검증 결과가 아니다. CNN 없는 초벌 점수는 GNINA 점수 순위와 상관이 낮아(`ρ=-0.152`) 단독 선별 기준으로 채택하지 않았다.
- 다음에는 ChEMBL DPP-4 활성 자료를 이용한 표적 특이 QSAR 모델의 교차검증을 수행해, 전체 후보의 빠른 예측을 후속 도킹 전단계에 사용할 수 있는지 판단한다.

## 5. 용어 설명 (초보자용)

| 용어 | 쉬운 설명 |
| --- | --- |
| **Virtual screening (가상 스크리닝)** | 컴퓨터 모델로 많은 화합물을 평가하고, 계산 결과에 따라 추가 검토 우선순위를 정하는 방법. |
| **Docking (도킹)** | 화합물이 단백질의 어느 부위에 어떤 자세로 붙을지 컴퓨터로 시뮬레이션하고, 결합이 얼마나 잘 될지 점수로 추정하는 방법. 열쇠(화합물)가 자물쇠(단백질)에 맞는지 맞춰 보는 것에 비유할 수 있다. |
| **GNINA** | 도킹을 수행하는 프로그램 중 하나. 딥러닝(CNN) 기반 점수 함수를 함께 사용해 결합 자세와 점수를 평가한다. 이 프로젝트에서는 GNINA v1.3.3을 기준 리간드 재도킹과 24개 양성 대조군 파일럿에 사용했으며, 대량 스크리닝 모델로 사용할지는 아직 확정되지 않았다. |
| **물리화학적 성질** | 분자량, 지용성(logP), 수소결합 주개/받개 수 등 화합물 자체의 성질. 약으로서 몸에 흡수되기 쉬운지 가늠하는 1차 기준으로 쓰인다. |
| **ADMET** | 약이 몸에서 겪는 과정인 흡수(Absorption), 분포(Distribution), 대사(Metabolism), 배설(Excretion)과 독성(Toxicity)의 줄임말. |
| **후보 물질** | 위 단계들을 거친 뒤 계산상 우선순위가 높다고 판단된 화합물. 약효가 입증된 물질이 아니다. |

## 6. 한계 및 주의사항

- 모델의 예측은 **실험적 효능이나 임상적 효과의 증명이 아니다.**
- 도킹 점수와 ADMET 예측값은 근사적인 추정이며, 실제 결합력·안전성과 다를 수 있다.
- 따라서 결과물은 "계산상 우선순위가 높은 후보"로만 표현하고, 예측값을 측정된 활성으로 서술하지 않는다.

## 7. 갱신 규칙

- 새로 확정된 사항(PDB 구조, 데이터 범위, 모델, 필터 기준 등)은 4절 표를 먼저 갱신한다.
- 확정 근거(출처 링크, 버전, 결정 이유)를 함께 기록한다.
- 계산 결과 자체는 이 문서가 아니라 `experiment/`에 기록한다.

## 8. ChEMBL 양성 대조군 파일럿 업데이트 (2026-12-14)

- ChEMBL 37 사람 DPP4 표적(`CHEMBL284`)에서 IC50/nM, pChEMBL >= 7 조건으로 조회했다. 2,511개 활동 기록에서 정규화·중복 제거와 반응성 작용기 제외를 거쳐 1,549개 구조가 남았고, Morgan 지문 기반 MaxMin 선택으로 24개를 준비했다.
- 이 24개는 이미 보고된 DPP-4 활성 화합물이며 입력 처리와 처리량 점검용 양성 대조군이다. 무작위 ChEMBL 표본이나 신규 후보가 아니며, 이 점수로 후보 순위를 결론내리지 않았다.
- GNINA v1.3.3 GPU 실행은 종료 코드 0으로 완료했다. 24개 모두 각각 9개 포즈(총 216개)를 반환했다. 상세 점수와 실행 정보는 `experiment/02_chembl_pilot/`에 있다.
- Docker 시작을 포함한 실행시간은 약 158초였다. 전체 2,921,148개에 비례 계산한 약 223일은 편향된 24개 실험의 단순 산술값이며 실제 예상시간이 아니다.
- GNINA는 receptor PDB 해석에서 Open Babel 방향족 결합 kekulization 경고와 24개 구조에 대해 총 26회의 초기 포즈 박스 경고를 냈다. 계산은 완료됐으나 대량 실행 전 수용체 결합차수와 박스 설정을 검토한다.
- 전체 스크리닝 데이터 범위, 모델, 필터 기준 및 최종 후보는 여전히 미정이다. 파일럿의 조건과 한계는 `experiment/02_chembl_pilot/METADATA.md`를 기준으로 한다.

## 9. GNINA 수용체·탐색 상자 진단 업데이트 (2026-12-15)

- `initial pose not within box` 로그는 입력 구조를 처음 읽을 때가 아니라 탐색 뒤 생성된 자세를 정제하는 과정에서 발생함을 GNINA 소스 코드로 확인했다.
- 파일럿에서 기본 `--autobox_add 4`보다 `--autobox_add 8`을 사용했을 때 상자 밖 재시도 메시지가 10회에서 2회로 줄었다. 기준 리간드 재도킹도 9개 자세와 RMSD `0.894920 Å`를 얻었다. 후속 파일럿에서 시험할 설정이며 대규모 스크리닝의 최종 설정으로 확정한 것은 아니다.
- 수용체 PDB의 Open Babel 방향족 결합 해석 경고는 PDBQT 대체 입력 비교로 GNINA 실행 중에는 피할 수 있었지만, PDBQT 변환 단계에서 경고가 남았다. 기준 리간드 하나의 결과가 동일했다는 점만 확인했으며, 수용체 준비와 광범위한 도킹 순위의 정확성이 검증된 것은 아니다.
- 수용체·상자 진단의 조건과 원자료는 `experiment/01_structure_validation/METADATA.md`와 `experiment/02_chembl_pilot/METADATA.md`에 기록했다.

## 10. ChEMBL DPP-4 QSAR 기준 모델 (2026-12-15)

- 사람 DPP-4(`CHEMBL284`)의 ChEMBL 37 표준 활성자료에서 정확한 IC50 기록 4,278건을 모으고, 화합물별 중앙값으로 통합해 3,920개 구조를 QSAR 입력으로 구성했습니다. 고유 Murcko scaffold는 비고리 구조를 각각 별도 그룹으로 처리했을 때 1,422개입니다.
- RDKit Morgan 지문(radius 2, 2048 bit)과 `RandomForestRegressor`를 사용했습니다. Murcko scaffold GroupKFold 5겹 검증 MAE 0.624, RMSE 0.854, R² 0.499였으며, 단순 평균 기준선 MAE는 0.959였습니다.
- 이 검증 결과는 모델을 후보 우선순위화에 시험할 근거는 되지만, 화학 계열 외삽의 불확실성과 ChEMBL 문헌 간 assay 차이를 해결하지는 않습니다. 예측값은 실험 활성이나 임상 효능이 아닙니다.
- 원자료, 준비 코드, 검증 예측 및 그림은 `experiment/03_screening_library/`에 보관했습니다. 전체 라이브러리 점수화와 점수에 따른 GNINA 후보 범위는 별도 단계에서 기록합니다.
- 시각화 지침 출처: Kassis, T. et al. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. arXiv:2609.00065. https://arxiv.org/abs/2609.00065

## 13. 전체 ChEMBL QSAR 및 GNINA 최종 결과

- 전체 ChEMBL 필터 통과 후보 1,813,583개를 DPP-4 QSAR로 점수화했습니다. 저장 점수(소수 넷째 자리) ≥7인 136,935개를 GNINA 우선순위군으로 구성했습니다. 반올림 전 정확한 ≥7 개수는 136,901개이며, 경계 직하 34개가 반올림으로 추가 포함됐으나 후속 계산도 완료했습니다. 이 기준은 계산상 우선순위이며 실험 활성 판정은 아닙니다.
- GNINA v1.3.3 본 계산은 137/137 청크 완료입니다. 3D 준비 성공 136,867개 전부 점수화해 410,601개 자세(각 화합물 3개)를 얻었고, 청크 실패·미완료는 없습니다. 실행 시간은 43.38시간입니다.
- 3D 실패 68개를 재시도해 15개를 복구했습니다. 별도 도킹에서 45개 자세를 얻었습니다. 53개는 구조 준비 실패로 도킹에서 제외했고, 비활성으로 해석하지 않습니다.
- GNINA 점수는 모델 예측값이며 실험 결합력이 아닙니다. 전체 점수표 및 요약은 `experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_full/`, 복구 분자 결과는 `experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_recovered/`, 재시도 내역은 `experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_full_retry/`에 있습니다.

## 14. ADMET-AI 및 우선순위군 통합 결과

- ADMET-AI 2.0.1(Chemprop 2.3.1)을 CPU에서 실행해 우선순위군 136,935개를 모두 예측했습니다. 고유 구조는 136,934개이며, 중복 구조 결과를 ChEMBL ID에 연결해 누락은 0개입니다. 실행 시간은 약 47분 25초입니다.
- QSAR·GNINA·ADMET 결과를 `molecule_chembl_id`로 병합했습니다. 통합표에는 136,935개가 있고, GNINA 점수는 136,882개에 연결됐습니다. 53개는 3D 구조 미복구로 점수가 없으며 활성/비활성 판정이 아닙니다.
- ADMET 분류 점수 0.8 이상은 검토 표식으로만 사용합니다. 이는 확률 보정이나 임상 안전 기준이 아니며, 이를 근거로 자동 탈락시키지 않습니다.
- 통합 결과: `experiment/03_screening_library/output/dpp4_integrated_priority_results.csv.gz`; GNINA 상위 100 검토표: `experiment/03_screening_library/output/dpp4_top100_gnina_review.csv`; 요약 그림: `experiment/03_screening_library/output/figures/dpp4_integrated_priority_results.png`.
- 입력 범위·판정 원칙·저장 규칙은 `experiment/03_screening_library/ADMET_SCREENING_PROTOCOL.md`에 기록했습니다.

## 15. QSAR 저점수 확장 탐색

- 예측 pChEMBL 7 미만을 비활성으로 간주하지 않습니다. 이를 확인하기 위해 6–7, 5–6, 5 미만 구간에서 각각 300개씩, 총 900개를 구조 다양성 및 점수 사분위 기준으로 선정했습니다. 재현 난수 시드는 `20261219`입니다.
- 3D 생성은 897개 성공, 3개 실패입니다. 성공한 897개는 동일 GNINA 설정으로 모두 점수화되어 2,691개 자세를 얻었습니다. ADMET-AI는 패널 900개를 모두 예측했습니다. 구조 보존 ETKDG 재시도 세 가지를 적용했지만 3개 모두 미복구입니다.
- 기존 우선순위군 GNINA CNN_VS 95백분위(6.150)보다 높은 패널 물질 25개를 확인했습니다. 구간별 수는 pChEMBL <5에서 5개, 5–6에서 7개, 6–7에서 13개입니다. 이는 탐색 표본에서 얻은 모델 점수 신호이며 전체 저점수군으로 일반화하거나 실험 결합력으로 해석하지 않습니다.
- 확장 통합표·요약·그림은 `experiment/03_screening_library/output/dpp4_low_qsar_expansion_integrated.csv.gz`, `dpp4_low_qsar_expansion_summary.json`, `figures/dpp4_low_qsar_expansion.png`입니다. 25개 검토 목록은 `dpp4_low_qsar_gnina_above_priority_p95_review.csv`입니다.
- 전체 계산 행 수·ID 대응·실패/누락·반올림 경계 감사 결과는 `experiment/03_screening_library/output/dpp4_calculation_audit.json`을 참고하세요.
- 이 900개 패널은 탐색용 표본이며 저점수 후보 전체를 대표하지 않습니다. 표본에서 발견한 결과를 나머지 1,676,648개로 일반화하지 않습니다. 패널 입력·선정 기준·실행 요약은 `experiment/03_screening_library/output/chembl37_dpp4_low_qsar_expansion_panel.csv.gz` 및 같은 폴더의 요약 JSON에 있습니다.

## 후보 우선 검토 목록

- 연합 점수를 임의로 만들지 않고, QSAR 우선순위군과 저점수 확장 패널을 구분해 10개를 우선 검토용으로 선정했습니다. 우선순위군 6개는 상위 100개 중 GNINA CNN_VS가 높고 ADMET 검토 플래그 1개 이하, 구조 경고 1개 이하인 물질에서 골격 중복을 피해 고르고, 확장 패널 4개는 우선순위군 CNN_VS 95백분위(6.1504)를 넘은 25개 중 같은 플래그/골격 조건으로 고르고 우선순위군과 중복되지 않는 골격을 선택했습니다.
- 후보 목록: `experiment/03_screening_library/output/dpp4_shortlist_review_10.csv`. 구조 그림: `experiment/03_screening_library/output/figures/dpp4_shortlist_structures.png`. 점수 비교 그림: `experiment/03_screening_library/output/figures/dpp4_shortlist_score_landscape.png`.
- 이는 계산 결과를 바탕으로 한 우선 검토 목록입니다. GNINA CNN_VS, QSAR pChEMBL, ADMET 예측값은 각기 다른 목적과 스케일을 가지므로 하나의 합성 점수로 연결하지 않았습니다. ADMET 플래그는 모델의 경고 표시이며 독성 또는 임상 안전성 결론이 아닙니다.


## 도킹 포즈 및 ChEMBL 활성 기록 점검

- 후보 10개의 GNINA 최고 CNN_VS 포즈를 추출해 활성부위 잔기와의 최소 거리를 계산했고, ChEMBL 37에서 사람 DPP-4(CHEMBL284) 활성 데이터를 조회했습니다. 후보 모두 인간 DPP-4 활성 기록이 조회되지 않아, 이를 비활성으로 해석하지 않았습니다.
- 방법·해석·수치 표·참고자료는 [`POSE_REVIEW.md`](experiment/03_screening_library/POSE_REVIEW.md)에, 원시 결과는 `experiment/03_screening_library/output/dpp4_shortlist_pose_review.csv`, `experiment/03_screening_library/output/dpp4_shortlist_residue_contacts.csv`, `experiment/03_screening_library/output/dpp4_shortlist_chembl_activity_crosscheck.csv`에 있습니다.
- 접촉 히트맵: `experiment/03_screening_library/output/figures/dpp4_shortlist_pose_contact_heatmap.png`; 선정 포즈: `experiment/03_screening_library/output/dpp4_shortlist_best_poses.sdf`; 재현 코드: `experiment/03_screening_library/analyze_dpp4_shortlist_poses.py`.
- N/O/S 원자 사이 거리를 극성 접촉 참고로만 사용했고, 수소결합으로 확정하지 않았습니다. 도킹 자세는 예측 결과이므로 실험적 억제 증거가 아닙니다.
- 10개 모두 GNINA 선택 포즈에서 Glu205/Glu206까지 최소 거리가 4 Å 이내였지만, 사람 DPP-4 실험 활성은 기록되지 않았습니다. 포즈 인접성은 실험 활성 증거가 아니며, 미측정은 비활성이 아닙니다.


## QSAR 학습 중첩 및 후보 후속 우선순위

- 후보 10개의 학습 화합물 최대 Morgan Tanimoto 유사도를 구하고, 유사 활성 학습 화합물과 우선 후보를 역할별로 구분했습니다. 결과와 개별 해석은 [`experiment/03_screening_library/CANDIDATE_SELECTION.md`](experiment/03_screening_library/CANDIDATE_SELECTION.md)에 있습니다.
- 학습 3,920개 중 435개가 스크리닝 풀에 남았고(모두 학습 median pChEMBL <6), 그중 5개가 QSAR 우선순위 큐에 포함되어 GNINA·ADMET를 수행했습니다. 계산은 보존하고 학습 ID 비포함 후보 집계에서만 제외했습니다.
- 학습 ID 제외 스크리닝 풀은 1,813,148개, 반올림 QSAR 우선순위 큐는 136,930개입니다. 그중 GNINA 136,877개가 점수를 얻었고, 53개는 기술적 3D 생성 미복구 항목입니다. ADMET는 학습 ID 제외 큐 136,930개 전체 계산을 확인했습니다. 원시 우선순위 큐의 34개 반올림 경계 포함은 그대로 표시합니다.
- 내용은 예측 순위화의 수정이며, 최종 실험 활성을 선언하는 것이 아닙니다. QSAR의 내부 검증 MAE는 0.624 pChEMBL이지만, 이는 전체 ChEMBL 라이브러리에 대한 외부 검증이 아닙니다.
- 결과 파일: `experiment/03_screening_library/output/dpp4_qsar_applicability_and_leakage_audit.json`, `experiment/03_screening_library/output/dpp4_training_overlap_in_screening.csv`, `experiment/03_screening_library/output/dpp4_nontraining_qsar_priority_queue.csv.gz`, `experiment/03_screening_library/output/dpp4_review_sets_training_similarity.csv`, `experiment/03_screening_library/output/dpp4_shortlist_top5_qsar_training_neighbors.csv`, `experiment/03_screening_library/output/figures/dpp4_shortlist_training_similarity.png`; 재현 코드: `experiment/03_screening_library/audit_dpp4_qsar_applicability.py`.


- 최종 역할별 후보 CSV에 포즈 모드 일관성을 추가했습니다. CHEMBL1185114는 GNINA 3개 포즈 모두 Glu205/Glu206/Ser630에 근접했고, CHEMBL5013572는 대체 포즈 2개가 탑 포즈에서 10 Å 가량 벗어났습니다. 독립 실행 또는 실험 결합 안정성은 아닙니다. 세부사항은 [`experiment/03_screening_library/CANDIDATE_SELECTION.md`](CANDIDATE_SELECTION.md)를 참고하세요.
- 결과: `experiment/03_screening_library/output/dpp4_candidate_pose_robustness.csv`, `experiment/03_screening_library/output/dpp4_candidate_pose_modes.csv`, `experiment/03_screening_library/output/figures/dpp4_candidate_pose_robustness.png`; 재현 코드: `experiment/03_screening_library/analyze_dpp4_pose_robustness.py`.


---

# 최종 보고서 작성 지침

이 문서는 OpenCode에서 **Solar Mini 4.5 (`upstage/solar-mini-4-5`, variant `max`)** 로 최종 보고서를 작성할 때 따라야 할 지침이다.

> 보고서 작성 모델: **Solar Mini 4.5 (`solar-mini-4-5`)**
> 모델/variant/컨텍스트 설정은 `/api/model/default`와 `/api/session/{sessionID}/context/usage`로 확인하고, 실제 값을 보고서에 기록한다. (아래 5절 참고)

## 1. 작성 전 읽어야 할 자료

보고서를 쓰기 전에 다음을 **먼저 모두 읽는다.**

1. 이 `skill/SKILL.md` — 프로젝트 범위, 보고서 지침, 결과 해석의 한계
2. `experiment/` 안의 실제 결과와 자료 (단계별 통과·제외 수, 입력·출력, 시각화 자료)
3. REINVENT 결과는 `experiment/04_reinvent/METADATA.md`, `output/dpp4_reinvent_integrated_summary.json`, `output/dpp4_reinvent_pareto_review_20.csv`, `output/figures/dpp4_reinvent_qsar_gnina_landscape.png`, `output/figures/dpp4_reinvent_pareto_structures.png`를 확인한다.

읽지 않은 자료의 내용을 추측해서 쓰지 않는다.

## 2. 사실성 원칙 (가장 중요)

- **실제로 수행하지 않은 실험, 결과, 수치, 후보 물질을 만들어내지 않는다.**
- 모델과 데이터의 **출처, 버전, 실행 조건**은 자료에 **기록되어 있을 때만** 보고서에 적는다.
  - 자료에 없으면 임의로 채우지 말고 **"확인 필요"** 로 표시한다.
- **계산 예측**과 **실험적으로 입증된 사실(또는 문헌 보고값)**을 문장 수준에서 분명히 구분한다.
  - 예: "도킹 점수상 상위였다" (O) / "효과가 입증되었다" (X)
  - 예: RCSB PDB 연결 논문 초록의 IC50 수치(2IIT 2.6 nM, 2FJP 6.3 nM 등)는 해당 문헌의 실험 보고값이며, 본 프로젝트의 가상 스크리닝 예측값이 아님을 분명히 구분한다.
- 분자 탐색 범위를 넓히는 방법(예: **REINVENT**)은 **실제로 사용한 경우에만** 설명한다. 사용하지 않았다면 언급하지 않는다.

## 3. 보고서에 포함할 내용

1. 질병과 타겟 선정 (제2형 당뇨병, DPP-4, 선정 근거와 출처)
2. 사용한 모델과 선택 이유
3. 단계별 후보 필터링 과정 (각 단계의 기준값, 입력 수, 통과 수, 제외 수)
4. 최종 후보의 분자 구조와 예측 결과
5. 한계와 해석상 주의 (예측은 실험적 효능·임상적 효과의 증명이 아님)
6. 재현 정보 (사용 모델명/variant, 데이터 출처, 실행 조건 — 자료에 있는 것만)

각 항목은 `experiment/`에 근거 자료가 있을 때만 구체적으로 작성한다. 근거가 없으면 "해당 없음" 또는 "확인 필요"로 둔다.

## 4. 형식 요건

- 보고서의 기본 목표는 **짧고 압축된 구성**이다. 핵심 방법·결과·한계만 남기고 배경 설명이나 같은 수치의 반복은 삭제한다.
- 결과 숫자와 기준은 본문에서 길게 나열하지 말고, 단계별 통과 수는 하나의 요약 표에 모은다. 본문은 표·그림에서 읽어야 할 핵심 결론만 짧게 설명한다.
- 각 단계는 가능한 한 `왜 했는가 → 무엇을 했는가 → 무엇을 얻었는가`를 1–3문장으로 정리한다. 근거 없는 수식어와 장황한 연결 문장을 쓰지 않는다.
- 표와 그림은 보고서에서 주장하는 내용을 직접 뒷받침할 때만 넣는다. 같은 정보를 표와 그래프에 중복해서 싣지 않는다.
- 그림 하나에는 질문 하나만 담고, 본문에서는 핵심 해석 한 문장과 필요한 한계만 설명한다. 그림 캡션은 데이터 범위·모델 점수/단위·핵심 비교를 짧게 밝힌다.
- **최대 20페이지** 조건 안에서 가능한 짧게 작성한다. 분량 자체를 채우기 위한 배경 설명, 부록, 반복 표는 넣지 않는다.
- **본문 글자 크기 11pt 고정**
- 최종 산출물은 DOCX 하나로 `report/` 폴더에 저장한다.

### 표와 그림 디자인 기준

- 흰 배경과 충분한 여백을 사용하고, 문서 전체에서 같은 글꼴·색상·선 굵기·범례 위치를 유지한다.
- 색상은 색각 이상 친화적인 2–3개 중심 색상으로 제한한다. 위험 경고에만 주황/빨강을 쓰고, 무지개 색상표·불필요한 그림자·3D 효과·장식 테두리는 쓰지 않는다.
- 축에는 변수명과 단위를 명시하고, 축 범위는 데이터 비교를 왜곡하지 않게 설정한다. 글자와 범례는 축소 출력에서도 읽히는 크기로 만든다.
- 범례는 짧은 이름을 쓰고, 겹치는 라벨·과도한 소수점·중복 격자선은 제거한다. 수치는 필요한 유효숫자만 남기고 표에서 소수점 자릿수를 통일한다.
- 표는 열을 최소화하고 비교 대상과 기준을 먼저 배치한다. 통과/제외 기준, 표본 수, 점수 방향은 표 제목이나 각주에서 바로 확인할 수 있게 한다.
- 캡션에는 예측 결과와 실험 사실을 구분하는 표현을 사용한다. 예: “모델 예측 점수 분포”, “도킹 점수 상위 화합물”.

## 5. 보고서 작성 모델 표기

- 본문 또는 표지 하단에 `보고서 작성 모델: Solar Mini 4.5 (solar-mini-4-5)`만 간단히 표시한다.
- variant, reasoning effort, 작성 환경, 컨텍스트/토큰 사용량, API 조회 내용, CLI 명령 등 보고서 생성 실행 조건은 문서에 싣지 않는다.
- 단, 가상 스크리닝 실험 자체의 모델명·버전·계산 설정은 재현 정보로 기록한다.

## 6. 작성 전 확인 사항 정리 (누락·모순 처리)

다음 경우에는 **임의로 메우거나 해석해서 맞추지 않는다.**

- 결과 파일이 누락된 경우
- 수치나 기록이 서로 모순되는 경우 (예: 단계별 통과 수 합계가 맞지 않음)
- 출처, 버전, 실행 조건이 불명확한 경우

대신 보고서 작성 **전에** 아래 형식으로 "확인 사항"을 정리해 사용자에게 먼저 알린다.

| 번호 | 확인 필요 항목 | 관련 파일 | 문제 유형 (누락/모순/불명확) | 비고 |
| --- | --- | --- | --- | --- |
| 1 | | | | |

사용자가 해소하기 전까지 해당 부분은 보고서에 "확인 필요"로 남긴다.

## 7. 수정 및 재생성 절차 (재현성)

보고서의 문체나 구성을 바꾸고 싶을 때는 **보고서 본문을 직접 고치지 않는다.**

1. 이 파일(`skill/SKILL.md`)을 수정한다.
2. 수정한 스킬과 스킬이 지정한 `experiment/` 결과를 기준으로 보고서를 **다시 생성**한다.
3. 보고서에는 Solar Mini 4.5 모델명만 적고, variant나 작성 당시 실행 조건은 적지 않는다.
4. 문서 본문은 사람이 직접 고치지 않고 스킬을 다듬어 다시 생성한다.

이렇게 하면 같은 지침과 자료로 같은 방향의 보고서를 다시 만들 수 있다.

## 8. 각 단계의 필요성과 얻은 결과 설명

보고서에서 실험이나 분석 단계를 소개할 때는 결과만 나열하지 말고, 아래 내용을 함께 설명한다.

1. **진행 이유:** 해결하려는 질문 또는 앞 단계에서 확인하지 못한 점
2. **선택 이유:** 해당 데이터·모델·방법·규모를 선택한 근거와 계산 자원 고려
3. **실제 결과:** 입력 수, 통과·제외 수, 주요 계산 결과와 발견된 문제
4. **다음 단계에 미친 영향:** 결과를 바탕으로 내린 결정 또는 남은 작업
5. **해석의 한계:** 이 결과만으로 주장할 수 없는 내용

필수 단계가 아닌 사전 점검이나 파일럿은 필수가 아니었다는 점과 수행 목적을 밝혀, 최종 후보 탐색과 혼동되지 않게 한다. 아직 진행하지 않은 단계는 계획과 실제 결과를 구분해 적고 결과를 만들어내지 않는다.

## 9. 압축 편집 점검

최종 저장 전에 아래 항목을 점검한다.

- 한 문단이 하나의 주장만 담고 있는가? 같은 사실을 본문·표·캡션에서 반복하지 않았는가?
- 그림과 표의 제목만 읽어도 무엇을 비교하는지 알 수 있는가? 독자가 기준값과 단위를 찾느라 본문을 뒤지지 않아도 되는가?
- 후보를 좁힌 결정과 그 근거가 표·그림에서 빠르게 보이는가?
- 현재 결과로 뒷받침되지 않는 설명이나 과도한 기전 추정이 남아 있지 않은가?
- 읽을 수 있는 글자 크기를 유지하면서 불필요한 페이지를 줄였는가?
