# 05. 합성 접근성(SA score) 계산

## 왜 했는가

REINVENT는 학습 분포에서 새 구조를 만들어내므로, 생성 구조가 **실제로 합성 가능한 범위에 있는지** 따로 확인하지 않으면 "점수만 높고 만들 수 없는 분자"를 후보로 제시할 위험이 있습니다. 기존 ChEMBL 화합물은 이미 합성·등록된 물질이므로, 이들의 분포를 기준선으로 두고 생성 구조와 비교했습니다.

## 무엇을 썼는가

- 지표: RDKit `Contrib/SA_Score`의 synthetic accessibility score (Ertl & Schuffenhauer, 2009). 1(쉬움)~10(어려움).
- 이 지표는 **모델 예측이 아니라** PubChem 조각 빈도와 구조 복잡도 항에서 계산하는 결정론적 값입니다. 따라서 학습/검증 절차가 없고, 같은 구조에는 항상 같은 값이 나옵니다.
- 계산 비용이 매우 낮아(화합물당 약 1 ms) 표본 추출 없이 **전수 계산**했습니다.

## 대상과 결과

| 집단 | 개수 | SA 중앙값 | 5–95 백분위 | SA > 6.0 |
| --- | ---: | ---: | --- | ---: |
| ChEMBL QSAR 우선순위군 | 136,935 | 3.154 | 2.271 – 4.439 | 115 |
| REINVENT 생성·필터 통과 | 1,751 | 2.849 | 1.980 – 4.351 | 3 |
| 역할별 후보 풀 | 10 | 3.464 | 2.413 – 4.278 | 0 |
| REINVENT 대표 검토 세트 | 11 | 3.129 | 2.458 – 3.775 | 0 |

- SMILES 파싱 실패는 네 집단 모두 0건입니다.
- **REINVENT 생성 구조의 SA 중앙값(2.849)이 기존 ChEMBL 우선순위군(3.154)보다 낮았습니다.** 즉 생성 구조가 기존 등록 화합물보다 합성 난도가 높아지는 방향으로 치우치지 않았습니다.
- 보고서 집중 비교 후보 5개와 REINVENT 검토 11개는 모두 SA 6.0 이하였습니다. 후보 풀 최고값은 CHEMBL1649911의 4.671입니다.

## 해석 한계

- 구간 경계 3.5 / 6.0은 **보고 편의를 위한 표시이며 원 논문의 합격 기준이 아닙니다.** 자동 탈락 기준으로 쓰지 않았습니다.
- SA score는 합성 경로를 제안하지 않고, 수율·시약 입수성·보호기 전략·입체 선택성을 고려하지 않습니다. 낮은 값이 합성 성공을 보장하지 않습니다.
- 이 지표는 조각 빈도에 기반하므로 **공개 데이터에 드문 신규 골격에 불리하게 작용**할 수 있습니다. 새 골격 탐색 후보의 값을 해석할 때 유의합니다.

## 저장 파일

- 후보별 값: `output/dpp4_sa_score_candidates.csv` (후보 풀 10개 + REINVENT 검토 11개, 구간 라벨 포함)
- 집단 요약: `output/dpp4_sa_score_summary.json`
- 분포 비교 그림: `output/figures/dpp4_sa_score_distribution.png`
- 재현 코드: `compute_sa_score.py` (의존성: rdkit, pandas, numpy, matplotlib)

## 참고 자료

- Ertl, P. & Schuffenhauer, A. Estimation of synthetic accessibility score of drug-like molecules based on molecular complexity and fragment contributions. *Journal of Cheminformatics* 1, 8 (2009). doi:10.1186/1758-2946-1-8
