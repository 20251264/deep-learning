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
- 주 우선 검토 후보 5개와 solubility·logP: `experiment/03_screening_library/output/dpp4_candidate_followup_tiers.csv`
- 5개 후보 구조와 ADMET 값 포함 원자료: `experiment/03_screening_library/output/dpp4_shortlist_review_10.csv` (후보 풀 10개 중 보고서 집중 비교 5개)
- 저 QSAR 확장 이유·결과: `experiment/03_screening_library/output/dpp4_low_qsar_expansion_summary.json`, `experiment/03_screening_library/output/figures/dpp4_low_qsar_expansion.png`
- REINVENT 실행·통합 요약: `experiment/04_reinvent/METADATA.md`, `experiment/04_reinvent/output/dpp4_reinvent_generation_summary.json`, `experiment/04_reinvent/output/dpp4_reinvent_integrated_summary.json`
- REINVENT 후보·그림: `experiment/04_reinvent/output/dpp4_reinvent_pareto_review_20.csv`, `experiment/04_reinvent/output/figures/dpp4_reinvent_qsar_gnina_landscape.png`, `experiment/04_reinvent/output/figures/dpp4_reinvent_pareto_structures.png`

이 중 핵심을 뒷받침하는 그림 4–6개만 골라 사용합니다. 24개 알려진 활성 화합물 파일럿과 100개 설정 벤치마크는 보고서 본문에서 다루지 않습니다. 이들은 실행 점검용 보조 계산이며, 전체 ChEMBL 스크리닝 결과와 후보 도출 근거에 포함하지 않습니다. 보고서의 입력 수와 통과·실패 수는 아래 통합 프로젝트 브리프와 해당 요약표를 대조합니다. 불일치가 있으면 수치를 임의로 맞추지 말고 해당 항목만 확인 필요로 표시합니다.

## 출력 규칙

- 결과물은 `report/` 안에 **최종 DOCX 하나만** 저장합니다. 새 최종 보고서를 만들 때 다른 파일을 추가하지 말고 기존 보고서를 새 파일로 대체합니다.
- 최대 10페이지, 본문 글자 크기 11pt 고정. 10페이지 안에 핵심 근거와 결과를 담고, 표·그림을 축소해 억지로 맞추지 않습니다. PDF를 별도로 만들지 않습니다.
- Solar Mini 4.5로 작성합니다. 보고서에는 작성 모델명만 한 줄로 표시하고, variant, 토큰 수, 컨텍스트 사용량, 컴팩션 상태, 실행 명령, 작성 당시 실행 조건은 넣지 않습니다. 실험에 사용한 QSAR·GNINA·ADMET 모델명과 계산 설정은 재현성을 위해 포함합니다.
- **결과를 중심으로 씁니다.** 본문의 대부분은 후보 물질의 구조와 모델 예측 비교, ADMET/물성, QSAR 저점수 탐색과 REINVENT의 화학 공간 확장 결과에 할애합니다. 배경과 계산 절차는 결과를 이해하는 데 필요한 만큼만 짧게 씁니다.
- 실행 시간(초·분·시간), 처리 속도, 청크 수, 재시도 횟수, 장시간 실행 기록, GPU/CPU 사용 시간은 보고서에 싣지 않습니다. 모델 선택 이유는 예측 목적, 성능 근거, 계산 자원 제약을 간단히 연결해 설명하되 소요 시간 비교로 설명하지 않습니다. 실패 복구 과정은 생략하고 최종 미복구 건수만 짧게 밝힙니다.
- 한국어로 간결하게 씁니다. 신약개발이나 분자모델링을 처음 접하는 독자도 따라오도록 전문 용어는 처음 나올 때 일상어로 한 문장 풀이를 붙입니다. 한 문장에 결과와 여러 조건을 한꺼번에 쌓지 말고, 문단은 핵심 메시지 하나만 담습니다. 긴 정보 나열은 단계 그림·간단한 표·짧은 캡션으로 바꿉니다. 같은 수치를 반복하지 않습니다.
- 첫 요약은 표를 넣지 않습니다. 목표·타겟, 수행한 계산, 핵심 결과, 주 우선 후보, 한계를 짧은 항목이나 간단한 흐름 그림으로만 보여줍니다. 긴 문단이나 수치 카드 표를 만들지 말고 중요한 결과만 간결하게 적습니다. 세부 수치와 근거는 본문에서 설명합니다.
- 질병·타겟 선정 근거, 모델과 선택 이유, 후보 구조와 역할별 우선순위, 주요 통과/미복구 규모, 탐색 범위 확장, 한계, 참고문헌, 간단한 재현 정보, **결론**을 포함합니다. 단계별 숫자를 전부 본문에 옮기지 말고 핵심 흐름도나 표에 압축합니다.
- QSAR·GNINA·ADMET 값은 예측입니다. 실험 효능·독성·임상 효과로 표현하지 않습니다. 구조 생성 실패나 ChEMBL 기록 미조회는 비활성이 아닙니다.
- 보고서에는 24개 알려진 활성 화합물 파일럿 및 100개 설정 벤치마크의 결과·소요시간·포즈 수를 포함하지 않습니다. 2IIT 기준 리간드 재도킹은 결합 구조 선택 및 도킹 설정 설명에 필요한 범위에서만 다룹니다.
- `CHEMBL1185114`는 계산상 우선 검토 후보이며, 활성 또는 약효가 확인된 물질로 표현하지 않습니다.
- 포즈 3개 비교는 한 GNINA 실행 내 반환 자세의 민감도 비교입니다. 독립 반복, 결합 안정성, 실험 증거가 아닙니다.
- 본문 마지막 내용 절은 **결론**으로 둡니다. 이번 계산에서 확인한 핵심 결과와 주 우선 검토 후보의 근거·불확실성만 요약합니다. 다음 단계 제안, 후속 실험 권고, 새 결과는 결론에 넣지 않습니다. 참고문헌은 결론 뒤에 별도 절로 둡니다.
- 요약 페이지는 `목표·타겟`, `수행 흐름`, `핵심 결과`, `주 우선 후보`, `한계`를 구분된 짧은 블록으로 배치합니다. 각 블록을 문단으로 길게 풀어 쓰지 않습니다.

## 가독성 및 페이지 배치 필수 점검

- 표와 그림은 페이지에서 읽을 수 있고 내용에 비례하는 크기로 배치합니다. 그래프는 본문 폭 대부분을 사용하되, 모든 그림을 크게 키우지는 않습니다. 축·범례·주석을 읽을 수 있는 범위에서 예시 보고서와 비슷한 밀도로 배치합니다.
- 분자 골격 구조는 예시 보고서처럼 한 그림 안에 **3열×2행 패널**로 모아 보여줍니다. 5개 집중 비교 후보는 한 패널에 배치하고, 각 구조는 패널 안에서 서로 비슷한 크기로 그립니다. 한 분자를 페이지 전체 크기로 확대하거나 분자마다 별도 그림으로 쪼개지 않습니다. 기준 크기는 예시의 6개 구조 패널처럼 본문 폭 약 16–17 cm, 높이 약 8–9 cm입니다. 구조 간 간격과 라벨은 읽을 수 있게 두되, 구조가 셀을 꽉 채우거나 지나치게 작아지지 않게 합니다. 각 구조 아래에는 ChEMBL ID와 짧은 역할만 표시하고, 점수는 필요한 경우 작은 보조 라벨로 붙입니다. 11개 REINVENT 구조 전체를 한 그림에 넣어 작게 만들지 말고, 대표 구조 패널과 간결한 후보 표를 함께 사용합니다.
- 예시 보고서처럼 제목·소제목·표/그림 캡션을 분명히 구분하고, 짧은 설명 문단과 시각 자료 중심으로 구성합니다. 문단 첫머리의 핵심 용어나 결론, 표에서 중요한 수치만 제한적으로 굵게 표시합니다. 문단 전체나 모든 숫자를 굵게 하지 않습니다. 본문 인용 번호와 참고문헌을 연결하고, 그림·표 캡션에도 출처 번호를 표시합니다.
- 표 글자를 줄여 억지로 한 페이지 폭에 맞추지 않습니다. 표 너비는 본문 영역 안에 맞추고, 열이 많으면 열을 줄이거나 표를 나눕니다. 필요한 경우 그 표가 있는 페이지만 가로 방향으로 설정합니다.
- 표의 머리글 행은 페이지가 넘어갈 때 반복하고, 한 데이터 행이 페이지 중간에서 잘리지 않도록 설정합니다. 셀 내용, 열 제목, 테두리, 그림, 캡션이 페이지 경계나 여백 밖으로 잘리지 않았는지 확인합니다.
- 요약에는 표를 넣지 않습니다. 본문 후보 비교표는 ID, 역할, QSAR, GNINA, 핵심 ADMET/구조 경고와 짧은 해석만 포함합니다. 열이 많아 읽기 어려우면 후보를 역할별로 나누거나 설명을 줄입니다.
- 표·그림의 크기를 줄여 페이지 수를 맞추지 않습니다. 불필요한 배경 설명, 상세 계산 절차, 실행 로그, 중복 수치와 부록을 먼저 줄이고, 최대 10페이지와 본문 11pt를 지킵니다.
- 페이지 위아래와 그림 주변에 내용 없이 큰 빈 공간이 남지 않도록 합니다. 제목 뒤 여백, 문단 간격, 표/그림 배치 간격을 일관되게 줄이고, 남은 공간에는 다음 문단이나 관련 그림을 자연스럽게 이어 배치합니다. 새 절마다 무조건 페이지 나누기를 넣지 말고, 절 제목이 페이지 아래에 홀로 남는 경우에만 다음 페이지로 넘깁니다.
- 표 안의 본문 글씨도 가능한 11pt로 유지하고, 캡션은 읽기 쉬운 크기(최소 9pt)를 사용합니다. 표를 한 페이지에 억지로 우겨 넣지 말고 필요한 경우 이어지는 페이지로 자연스럽게 나눕니다.
- DOCX를 저장한 뒤 페이지별 렌더링 또는 인쇄 미리보기를 열어 요약, 표, 그래프, 결론을 확인합니다. 잘림·겹침·너무 작은 글자가 하나라도 있으면 레이아웃을 고쳐 다시 저장합니다.
- 참고문헌 절이 문서 끝부분에 있는지 확인합니다. 본문에서 인용한 모든 자료를 참고문헌에 싣고, 참고문헌의 모든 항목도 본문이나 그림/표에서 실제 인용합니다. URL만 나열하지 말고 저자 또는 기관, 문서/논문 제목, 저널·발행처, 연도, DOI나 URL을 적습니다. DPP-4와 제2형 당뇨병 관계를 뒷받침하는 DailyMed 공식 처방 정보와 Deacon 리뷰, 선택한 DPP-4 구조의 RCSB PDB 출처를 포함합니다.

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
- DPP-4는 GLP-1과 GIP를 불활성화하는 효소다. 이 인크레틴 호르몬들은 포도당 의존성 인슐린 분비와 혈당 조절에 관여하므로, DPP-4 억제는 이 신호를 연장하는 제2형 당뇨병 치료 전략의 근거가 된다. DailyMed의 JANUVIA(시타글립틴) 공식 처방 정보는 성인 제2형 당뇨병 혈당 조절 적응증과 GLP-1/GIP 분해 억제 기전을 명시한다. 이 연결을 서술하는 문장 바로 뒤에 [DailyMed 공식 처방 정보](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1b03c82f-b52e-4092-b9dc-f2c9b0d6ab40)를 인용한다. 약리학적 배경에는 Deacon, *Dipeptidyl peptidase 4 inhibitors in the treatment of type 2 diabetes mellitus*, *Nature Reviews Endocrinology* (2020), [doi:10.1038/s41574-020-0399-8](https://doi.org/10.1038/s41574-020-0399-8)를 함께 인용하고 참고문헌에 완전한 서지정보를 적는다.
- 사람 DPP-4와 소분자 억제제가 결합한 구조가 공개되어 있어 **구조 기반 스크리닝**에 활용할 수 있다.
  - 비교 검토한 PDB 구조: **2IIT**, **2FJP**, **2ONC**
  - 비교 검토 결과, **2IIT Chain A**를 최종 구조로 선정했다(선정 근거와 구조 파일 검토는 아래 2-1절, 2-2절 및 4절 참고).
  - 2IIT Chain A와 공결정 리간드 872로 GNINA v1.3.3 기준 리간드 재도킹을 수행했다. 재현 입력·설정·결과는 `experiment/01_structure_validation/`에 기록했다.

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
| 계산상 우선 후보 | **후속 검토 목록 구성** | 넓은 후보 풀 10개 중 역할별 집중 비교 5개를 `dpp4_candidate_followup_tiers.csv`에 정리. CHEMBL1185114는 주 우선 검토 후보이며, 약효가 확인된 최종 물질은 아님 |

> QSAR 저점수 후보를 모두 버리지 않고 살펴보기 위해 pChEMBL <5, 5–6, 6–7에서 각 300개씩 총 900개를 골라 GNINA·ADMET을 계산했습니다. 이는 QSAR가 내부 골격 분할에서 pChEMBL 7 기준 재현율 74.5%였고, 전체 라이브러리 외부 검증이 아니기 때문입니다. 표본에서 25개가 우선순위군 GNINA CNN_VS 95백분위를 넘었지만, 이 비확률 표본은 나머지 1,676,648개를 대표하지 않습니다. REINVENT에서는 유효 구조 2,494개를 만들었고, 동일 필터 통과 비동일 구조 1,751개 중 ADMET 1,751개, GNINA 1,745개를 계산했습니다. 나머지 6개는 3D 구조 미복구입니다.

## 4-2. ChEMBL 전체 구조 기반 후보 풀 및 처리량 (2026-12-15)

- ChEMBL 37에는 2,921,148개 분자 등록이 있고, MOL 구조가 제공된 2,897,819개를 전부 처리했다. 구조 파일이 없는 23,329개는 분자 계산 입력이 없었다. 이 중 1,813,583개가 RDKit 기반 분자량·logP·Rule-of-Five와 단일 성분·중원자 수·전하·원소 필터를 통과했다.
- 전체 후보표는 `experiment/03_screening_library/output/chembl37_full_catalog_prefiltered_candidates.csv.gz`에 저장했다. 원자료는 공식 ChEMBL 다운로드 파일이며 체크섬·재현 절차는 실험 메타데이터에 기록했다.
- DPP-4 억제제 중 니트릴-Ser630 가역 공유결합 계열이 알려져 있어 니트릴 등 반응성 작용기를 일괄 제거하지 않고 표지만 저장했다.
- 대규모 도킹은 GNINA v1.3.3, `exhaustiveness=4`, 화합물당 최대 3개 자세, CNN rescore, `autobox_add=8`로 실행했다. 전체 후보에 비용이 낮은 QSAR를 먼저 적용하고, GNINA·ADMET 후속 계산 범위를 우선순위군과 저점수 탐색 패널로 정했다.

## 5. 용어 설명 (초보자용)

| 용어 | 쉬운 설명 |
| --- | --- |
| **Virtual screening (가상 스크리닝)** | 컴퓨터 모델로 많은 화합물을 평가하고, 계산 결과에 따라 추가 검토 우선순위를 정하는 방법. |
| **Docking (도킹)** | 화합물이 단백질의 어느 부위에 어떤 자세로 붙을지 컴퓨터로 시뮬레이션하고, 결합이 얼마나 잘 될지 점수로 추정하는 방법. 열쇠(화합물)가 자물쇠(단백질)에 맞는지 맞춰 보는 것에 비유할 수 있다. |
| **GNINA** | 도킹을 수행하는 프로그램 중 하나. 딥러닝(CNN) 기반 점수 함수를 함께 사용해 결합 자세와 점수를 평가한다. 이 프로젝트에서는 GNINA v1.3.3을 기준 리간드 재도킹과 ChEMBL 우선순위군·저점수 탐색 표본·REINVENT 생성물의 후속 계산에 사용했다. |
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

## 9. GNINA 수용체·탐색 상자 진단 업데이트 (2026-12-15)

- `initial pose not within box` 메시지는 GNINA 탐색 자세를 상자 안에서 정제하는 단계와 연관됨을 소스 코드에서 확인했다. 기준 리간드 재도킹에서 `autobox_add=8`일 때 9개 자세와 RMSD `0.894920 Å`를 얻었다.
- 수용체 PDB의 Open Babel 방향족 결합 해석 경고는 PDBQT 대체 입력 비교로 GNINA 실행 중에는 피할 수 있었지만, PDBQT 변환 단계에서 경고가 남았다. 기준 리간드 하나의 결과가 동일했다는 점만 확인했으며, 수용체 준비와 광범위한 도킹 순위의 정확성이 검증된 것은 아니다.
- 수용체·상자 진단의 조건과 원자료는 `experiment/01_structure_validation/METADATA.md`에 기록했다.

## 10. ChEMBL DPP-4 QSAR 기준 모델 (2026-12-15)

- 사람 DPP-4(`CHEMBL284`)의 ChEMBL 37 표준 활성자료에서 정확한 IC50 기록 4,278건을 모으고, 화합물별 중앙값으로 통합해 3,920개 구조를 QSAR 입력으로 구성했습니다. Murcko 골격은 1,410개이며, 골격 없는 비고리 12개를 검증에서 개별 그룹으로 두어 총 1,422개 분할 그룹을 사용했습니다.
- RDKit Morgan 지문(radius 2, 2048 bit)과 `RandomForestRegressor`를 사용했습니다. Murcko scaffold GroupKFold 5겹 검증 MAE 0.624, RMSE 0.854, R² 0.499였으며, 단순 평균 기준선 MAE는 0.959였습니다.
- 이 검증 결과는 모델을 후보 우선순위화에 시험할 근거는 되지만, 화학 계열 외삽의 불확실성과 ChEMBL 문헌 간 assay 차이를 해결하지는 않습니다. 예측값은 실험 활성이나 임상 효능이 아닙니다.
- 원자료, 준비 코드, 검증 예측 및 그림은 `experiment/03_screening_library/`에 보관했습니다. 전체 라이브러리 점수화와 점수에 따른 GNINA 후보 범위는 별도 단계에서 기록합니다.
- 시각화 지침 출처: Kassis, T. et al. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. arXiv:2609.00065. https://arxiv.org/abs/2609.00065

## 13. 전체 ChEMBL QSAR 및 GNINA 최종 결과

- 전체 ChEMBL 필터 통과 후보 1,813,583개를 DPP-4 QSAR로 점수화했습니다. 저장 점수(소수 넷째 자리) ≥7인 136,935개를 GNINA 우선순위군으로 구성했습니다. 반올림 전 정확한 ≥7 개수는 136,901개이며, 경계 직하 34개가 반올림으로 추가 포함됐으나 후속 계산도 완료했습니다. 이 기준은 계산상 우선순위이며 실험 활성 판정은 아닙니다.
- GNINA v1.3.3은 우선순위군 136,882개에 점수를 반환해 총 **410,646개 자세**를 생성했습니다. 53개는 3D 구조 준비가 복구되지 않아 점수가 없습니다.
- 3D 실패 68개를 재시도해 15개를 복구했습니다. 별도 도킹에서 45개 자세를 얻었습니다. 53개는 구조 준비 실패로 도킹에서 제외했고, 비활성으로 해석하지 않습니다.
- GNINA 점수는 모델 예측값이며 실험 결합력이 아닙니다. 전체 점수표 및 요약은 `experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_full/`, 복구 분자 결과는 `experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_recovered/`, 재시도 내역은 `experiment/03_screening_library/output/dpp4_gnina_queue/qsar_ge7_full_retry/`에 있습니다.

## 14. ADMET-AI 및 우선순위군 통합 결과

- ADMET-AI 2.0.1(Chemprop 2.3.1)은 우선순위군 136,935개를 모두 예측했습니다. 고유 구조는 136,934개이며, 중복 구조 결과를 ChEMBL ID에 연결해 누락은 0개입니다.
- QSAR·GNINA·ADMET 결과를 `molecule_chembl_id`로 병합했습니다. 통합표에는 136,935개가 있고, GNINA 점수는 136,882개에 연결됐습니다. 53개는 3D 구조 미복구로 점수가 없으며 활성/비활성 판정이 아닙니다.
- ADMET 분류 점수 0.8 이상은 검토 표식으로만 사용합니다. 이는 확률 보정이나 임상 안전 기준이 아니며, 이를 근거로 자동 탈락시키지 않습니다.
- 통합 결과: `experiment/03_screening_library/output/dpp4_integrated_priority_results.csv.gz`; GNINA 상위 100 검토표: `experiment/03_screening_library/output/dpp4_top100_gnina_review.csv`; 요약 그림: `experiment/03_screening_library/output/figures/dpp4_integrated_priority_results.png`.
- 입력 범위·판정 원칙·저장 규칙은 `experiment/03_screening_library/ADMET_SCREENING_PROTOCOL.md`에 기록했습니다.

## 15. QSAR 저점수 확장 탐색

- 저점수 후보를 전부 비활성으로 간주하지 않은 이유는 pChEMBL ≥7 기준 scaffold GroupKFold 재현율이 74.5%였고, 이 검증이 전체 ChEMBL에 대한 외부 검증이 아니기 때문입니다. 6–7, 5–6, 5 미만 구간에서 각각 300개씩 총 900개를 구조 다양성과 점수 사분위를 고려해 선정했습니다. 난수 시드는 `20261219`입니다.
- 3D 생성은 897개 성공, 3개 실패입니다. 성공한 897개는 동일 GNINA 설정으로 모두 점수화되어 2,691개 자세를 얻었습니다. ADMET-AI는 패널 900개를 모두 예측했습니다. 구조 보존 ETKDG 재시도 세 가지를 적용했지만 3개 모두 미복구입니다.
- 기존 우선순위군 GNINA CNN_VS 95백분위(6.150)보다 높은 패널 물질 25개를 확인했습니다. 구간별 수는 pChEMBL <5에서 5개, 5–6에서 7개, 6–7에서 13개입니다. 이는 탐색 표본에서 얻은 모델 점수 신호이며 전체 저점수군으로 일반화하거나 실험 결합력으로 해석하지 않습니다.
- 확장 통합표·요약·그림은 `experiment/03_screening_library/output/dpp4_low_qsar_expansion_integrated.csv.gz`, `dpp4_low_qsar_expansion_summary.json`, `figures/dpp4_low_qsar_expansion.png`입니다. 25개 검토 목록은 `dpp4_low_qsar_gnina_above_priority_p95_review.csv`입니다.
- 전체 계산 행 수·ID 대응·실패/누락·반올림 경계 감사 결과는 `experiment/03_screening_library/output/dpp4_calculation_audit.json`을 참고하세요.
- 이 900개 패널은 탐색용 표본이며 저점수 후보 전체를 대표하지 않습니다. 표본에서 발견한 결과를 나머지 1,676,648개로 일반화하지 않습니다. 패널 입력·선정 기준·실행 요약은 `experiment/03_screening_library/output/chembl37_dpp4_low_qsar_expansion_panel.csv.gz` 및 같은 폴더의 요약 JSON에 있습니다.

## REINVENT 구조 탐색 확장

- ChEMBL 기반 계산 후보 10개를 씨앗으로 Mol2Mol을, PubChem prior를 이용해 독립 de novo 생성을 실행했습니다. 유효 생성 구조는 2,494개(각 생성기의 sanitizer 탈락 포함 요청 수는 3,000개)입니다.
- 같은 MW/logP/Lipinski 전처리와 프로젝트 비교자료·시드와의 exact-match 제외 후 1,751개를 후속 모델 대상으로 남겼습니다. 이 중 ADMET-AI 예측은 1,751개, GNINA 점수는 1,745개에서 완료됐고 6개는 구조 보존 3D 재시도 후에도 미복구입니다.
- 프로젝트에서 사용한 ChEMBL 구조 풀과 비교해 799개의 통과 분자가 관찰된 Murcko 골격을 갖지 않았습니다. 비고리 구조 36개는 Murcko 골격 집계에서 따로 다뤘습니다. 이는 해당 비교 풀 대비 scaffold 차이이며 공개 화학공간 전체의 신규성이나 특허성을 뜻하지 않습니다.
- QSAR 학습 구조와 최대 Morgan Tanimoto 0.85 이상인 3개뿐이라 생성 구조의 QSAR는 외삽 불확실성이 큽니다. QSAR와 GNINA를 각각 최대화한 Pareto 집합은 12개, 골격 중복을 줄인 검토 세트는 11개입니다. ADMET을 합성 단일 점수로 섞지 않았습니다.
- 실행 설정·실패 수·결과 해석은 `experiment/04_reinvent/METADATA.md`를 따른다. 전체 통합표, 11개 검토 후보, 점수 비교 그림과 구조 그림은 위 보고서용 결과 파일 목록을 사용합니다.

## 물성·용해도 해석

- ChEMBL 전체 전처리와 REINVENT 생성물의 저비용 물성 필터는 분자량·RDKit Crippen logP·Lipinski 위반 등을 사용했습니다. ADMET-AI의 `Solubility_AqSolDB`는 수용해도 회귀 예측이며 단위는 log10(mol/L)입니다. 더 큰(덜 음수인) 값이 상대적으로 높은 예측 용해도를 뜻합니다.
- 기존 우선순위군의 Solubility_AqSolDB 25백분위는 -4.966 log10(mol/L)입니다. 후보 5개 예측값은 CHEMBL1185114 -3.953, CHEMBL1739445 -2.577, CHEMBL1649911 -1.602, CHEMBL4781268 -5.925, CHEMBL5013572 -1.889입니다. CHEMBL4781268은 이 탐색용 하위 25% 경고에 해당합니다.
- 이 상대 경고는 절대 용해도 기준이나 자동 탈락 기준이 아닙니다. 보고서 표에 후보별 예측값과 단위를 제시하고, QSAR·GNINA·다른 ADMET 예측과 함께 검토하되 실험 측정값처럼 쓰지 않습니다. 단위 출처는 [ADMET-AI 공식 endpoint 자료](https://github.com/swansonk14/admet_ai/blob/main/admet_ai/resources/data/admet.csv)입니다.

## 후보 우선 검토 목록

- 전체 역할별 후보 풀은 QSAR 우선순위군 6개와 저점수 확장군 4개, 총 10개입니다. 보고서의 집중 비교 목록은 이 10개 중 역할을 대표하는 5개(`dpp4_candidate_followup_tiers.csv`)로 고정합니다: 우선순위군 3개와 저점수 확장군 2개입니다. `dpp4_shortlist_review_10.csv`는 10개 전체 풀과 구조·Solubility_AqSolDB 값을 보존합니다.
- 10개 전체의 구조·점수 그림은 `experiment/03_screening_library/output/figures/dpp4_shortlist_structures.png`, `dpp4_shortlist_score_landscape.png`입니다. 5개 집중 비교 및 포즈 결과는 `dpp4_candidate_followup_tiers.csv`, `dpp4_candidate_pose_robustness.csv`, `figures/dpp4_candidate_pose_robustness.png`에 있습니다.
- 합성 점수는 만들지 않았습니다. QSAR pChEMBL, GNINA CNN_VS, 물성·ADMET 값은 서로 다른 의미와 단위이므로 각각 비교하고, 모든 점수는 계산상 검토 신호로만 설명합니다.


## 도킹 포즈 및 ChEMBL 활성 기록 점검

- 집중 비교 후보 5개의 GNINA 자세를 분석했습니다. 5개 모두 ChEMBL 37 사람 DPP-4(CHEMBL284) 활성 기록이 조회되지 않았지만, 이를 비활성으로 해석하지 않았습니다.
- 방법·해석·수치 표·참고자료는 [`POSE_REVIEW.md`](experiment/03_screening_library/POSE_REVIEW.md)에, 원시 결과는 `experiment/03_screening_library/output/dpp4_shortlist_pose_review.csv`, `experiment/03_screening_library/output/dpp4_shortlist_residue_contacts.csv`, `experiment/03_screening_library/output/dpp4_shortlist_chembl_activity_crosscheck.csv`에 있습니다.
- 접촉 히트맵: `experiment/03_screening_library/output/figures/dpp4_shortlist_pose_contact_heatmap.png`; 선정 포즈: `experiment/03_screening_library/output/dpp4_shortlist_best_poses.sdf`; 재현 코드: `experiment/03_screening_library/analyze_dpp4_shortlist_poses.py`.
- N/O/S 원자 사이 거리를 극성 접촉 참고로만 사용했고, 수소결합으로 확정하지 않았습니다. 도킹 자세는 예측 결과이므로 실험적 억제 증거가 아닙니다.
- 집중 비교 5개 모두 GNINA 선택 포즈에서 Glu205/Glu206까지 최소 거리가 4 Å 이내였습니다. 포즈 인접성은 활성이나 결합 안정성의 증거가 아닙니다.


## QSAR 학습 중첩 및 후보 후속 우선순위

- 10개 후보 풀의 학습 화합물 최대 Morgan Tanimoto 유사도를 구했고, 5개 집중 비교 후보를 역할별로 정리했습니다. 결과와 개별 해석은 [`experiment/03_screening_library/CANDIDATE_SELECTION.md`](experiment/03_screening_library/CANDIDATE_SELECTION.md)에 있습니다.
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
5. REINVENT를 사용해 넓힌 화학 공간과 생성·필터·후속 계산 결과
6. 한계와 해석상 주의 (예측은 실험적 효능·임상적 효과의 증명이 아님)
7. 재현 정보 (보고서 작성 모델명, 계산 모델명·버전, 데이터 출처, 실험 계산 설정 — 자료에 있는 것만)

각 항목은 `experiment/`에 근거 자료가 있을 때만 구체적으로 작성한다. 근거가 없으면 "해당 없음" 또는 "확인 필요"로 둔다.

## 4. 형식 요건

- 보고서의 기본 목표는 **짧고 압축된 구성**이다. 핵심 방법·결과·한계만 남기고 배경 설명이나 같은 수치의 반복은 삭제한다.
- 결과 숫자와 기준을 문장으로 길게 나열하지 않는다. 단계별 통과 수는 한 개의 파이프라인 흐름도에 모으고, 본문은 그림에서 읽어야 할 결론만 1–2문장으로 설명한다. 첫 요약에는 표를 두지 않는다.
- 각 단계는 가능한 한 `왜 했는가 → 무엇을 했는가 → 무엇을 얻었는가`를 1–3문장으로 정리한다. 근거 없는 수식어와 장황한 연결 문장을 쓰지 않는다.
- 표와 그림은 보고서에서 주장하는 내용을 직접 뒷받침할 때만 넣는다. 같은 정보를 표와 그래프에 중복해서 싣지 않는다.
- 그림 하나에는 질문 하나만 담고, 본문에서는 핵심 해석 한 문장과 필요한 한계만 설명한다. 그림 캡션은 데이터 범위·모델 점수/단위·핵심 비교를 짧게 밝힌다.
- 글보다 결과 시각화가 중심이 되게 한다. 4–6개 정도의 핵심 시각 자료를 사용하고, 예를 들면 단계별 후보 수 흐름도, QSAR 검증/전체 점수 분포, 5개 후보의 QSAR·GNINA·핵심 ADMET 비교, 중간 크기의 분자 구조 패널, REINVENT 점수·구조 확장 결과를 보여준다. 표는 2–3개 안에서 역할을 합쳐 구성한다(모델별 역할·선택 이유, 5개 후보 비교, 필요할 때만 REINVENT 대표 구조). 같은 정보를 그림과 표에 중복하지 않는다. 그림/표마다 메시지 하나와 짧은 캡션만 두고, 장황한 해설 문단은 쓰지 않는다.
- **참고문헌** 절을 별도로 두고, 본문 인용은 `[1]`, `[2]` 형식으로 일관되게 번호를 매긴다. 캡션에 표시한 출처 번호도 참고문헌 항목과 대응시킨다.
- **결론**은 이번 계산의 핵심 결과와 계산상 후보 우선순위·불확실성만 간결히 요약한다. 다음 단계나 후속 연구 제안은 결론에서 제외한다.
- **최대 10페이지**로 작성한다. 분량을 채우기 위한 배경 설명, 부록, 반복 표는 넣지 않는다. 페이지 수를 줄일 때 글자·그림·구조를 작게 만들지 말고 불필요한 내용을 덜어낸다.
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

- 본문 또는 표지 하단에 `보고서 작성 모델: Solar Mini 4.5`만 간단히 표시한다. (추가 공지로 Solar Mini 4.5 사용이 허용됨)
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

보고서에서 계산 방법을 설명할 때는 긴 작업 일지를 쓰지 않는다. 필요한 경우에만 아래 요소를 짧게 연결한다.

1. **진행 이유:** 해결하려는 질문 또는 앞 단계에서 확인하지 못한 점
2. **선택 이유:** 해당 데이터·모델·방법·규모를 선택한 근거와 계산 자원 고려
3. **주요 결과:** 후보 수, 모델 예측, 대표 구조와 해석상 주의
4. **다음 단계에 미친 영향:** 결과를 바탕으로 내린 결정 또는 남은 작업
5. **해석의 한계:** 이 결과만으로 주장할 수 없는 내용

최종 후보 탐색과 직접 관련된 계산만 본문에 포함한다. 범위에서 제외한 보조 점검을 서술하지 않는다. 아직 진행하지 않은 단계는 계획과 실제 결과를 구분해 적고 결과를 만들어내지 않는다.

## 9. 압축 편집 점검

최종 저장 전에 아래 항목을 점검한다.

- 한 문단이 하나의 주장만 담고 있는가? 같은 사실을 본문·표·캡션에서 반복하지 않았는가?
- 그림과 표의 제목만 읽어도 무엇을 비교하는지 알 수 있는가? 독자가 기준값과 단위를 찾느라 본문을 뒤지지 않아도 되는가?
- 후보를 좁힌 결정과 그 근거가 표·그림에서 빠르게 보이는가?
- 현재 결과로 뒷받침되지 않는 설명이나 과도한 기전 추정이 남아 있지 않은가?
- 읽을 수 있는 글자 크기를 유지하면서 불필요한 페이지를 줄였는가?
