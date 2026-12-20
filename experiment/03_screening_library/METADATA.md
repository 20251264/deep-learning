# ChEMBL 전체 구조 기반 DPP-4 스크리닝 후보 구성 및 처리량 점검

## 단계의 목적과 현재 결론

앞서 만든 1,000개 목록은 6,000개 표본에서 추린 초기 실행용 목록이었습니다. 전체 ChEMBL을 대표하지 않으므로, 이번에는 ChEMBL 37의 구조 자료를 모두 순회해 저비용 구조·물성 기준을 적용했습니다. 그 결과 **1,813,583개**가 다음 단계의 후보 풀에 남았습니다.

이 숫자는 도킹을 통과한 화합물 수나 활성 후보 수가 아닙니다. 전체 후보 QSAR 점수화와 우선순위군 GNINA·ADMET 계산은 완료했습니다. 저장 QSAR 점수(소수 넷째 자리) 기준 136,935개를 우선순위 큐로 사용했고, 정확한 구조 준비 실패는 본문에 따로 기록했습니다. 저점수 확장 패널 900개도 계산하고 실패 3개를 재시도했으나 복구하지 못했습니다. 예측값은 실험 활성 측정치가 아닙니다.

## 자료 출처와 전체 순회

- 자료: [ChEMBL 37 공식 대량 다운로드](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/)의 `chembl_37_chemreps.txt.gz` (압축 약 279 MB).
- 공식 체크섬: SHA-256 `ea6181ce8dc7af41974e35b92e1febb0c9dcbe2c62f7ccc4a5d983ac19f696e7` ([체크섬 파일](https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/checksums.txt)). 압축 파일은 로컬 캐시에 두고 Git 저장소에는 넣지 않았습니다.
- ChEMBL 37에는 2,921,148개 화합물이 기록되어 있습니다. 구조 자료에는 SMILES가 있는 2,897,819개 레코드가 들어 있었으며, 23,329개 차이는 구조 파일에서 읽을 수 있는 SMILES가 없는 레코드에 해당합니다.
- 공식 문서는 전체 화합물 구조 SDF와 데이터베이스 덤프를 대량 다운로드할 수 있다고 안내합니다([ChEMBL 다운로드 안내](https://chembl.gitbook.io/chembl-interface-documentation/downloads), [구조 자료 질문](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/drug-and-compound-questions)).
- ChEMBL 데이터 이용 조건과 인용은 공식 배포본의 `LICENSE`, `REQUIRED.ATTRIBUTION`을 따릅니다. 데이터베이스 라이선스는 CC BY-SA 3.0입니다.

## 저비용 필터와 결과

`filter_full_chembl37.py`가 압축 구조 파일을 스트리밍으로 읽고 12개 CPU 작업으로 처리했습니다. DPP-4 pChEMBL 6 이상 기록 화합물 3,698개와 앞서 사용한 양성 대조군은 제외했습니다. 이 구조 ID 목록은 `input/chembl37_dpp4_pchembl_ge6_activities.json` 및 기존 대조군 표에서 가져왔습니다.

| 순서대로 적용한 기준 | 제외 수 |
| --- | ---: |
| 알려진 pChEMBL 6 이상 DPP-4 화합물 및 양성 대조군 | 3,698 |
| 유효하지 않은 SMILES | 15 |
| 다중 성분 구조(염 등) | 120,064 |
| 중원자 15–50개 범위 밖 | 182,981 |
| 순전하 -1–+1 범위 밖 | 2,609 |
| C/N/O/S/P/F/Cl/Br/I 이외 원소 포함 | 13,386 |
| RDKit 분자량 200–500 Da 범위 밖 | 467,840 |
| RDKit MolLogP -1–5 범위 밖 | 285,259 |
| RDKit Lipinski 위반 1개 이상 | 8,384 |
| **필터 통과** | **1,813,583** |

제외 수는 표의 순서대로 처음 위반한 기준에만 한 번씩 집계했습니다. 구조 자료에 없는 23,329개는 위 표의 입력 레코드 수에 포함되지 않습니다. 실제 ChEMBL API의 저장 물성으로 조회한 1,900,226개와 이번 수치가 완전히 같지는 않습니다. 이번 전체 계산은 chemreps의 SMILES에서 RDKit으로 물성을 다시 계산했기 때문에, 저장 물성과 정의·반올림 차이가 있을 수 있습니다.

반응성 작용기는 일괄 제외하지 않고 니트릴, 알데하이드, 아실 할라이드, 에폭사이드, α,β-불포화 카보닐 표지를 후보표에 보존했습니다. 특히 DPP-4 억제제 중에는 니트릴이 촉매 잔기 Ser630과 가역 공유결합을 형성하는 계열이 알려져 있습니다([DPP-IV–삭사글립틴 결합 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC2222712/)). 이전 1,000개 초기 목록은 니트릴을 포함한 일부 작용기를 제외했으므로 전체 후보 풀을 대신하지 않습니다. 이번 전체 순회 기준에서는 이 편향을 수정했습니다.

**한계:** pChEMBL 6 이상 기록이 없다는 것은 실험적으로 비활성이라는 뜻이 아닙니다. ChEMBL 구조 파일에는 분자 유형 메타데이터가 함께 들어 있지 않으므로 이번 전체 필터는 개별 `molecule_type` 필드를 직접 적용하지 않았습니다. 필터 통과 여부도 결합력이나 약효를 뜻하지 않습니다.

## 계산 자원과 GNINA 처리량 비교

로컬 시스템은 RTX 4060 8 GB, Docker에서 인식되는 CPU 28개, 메모리 약 16 GB입니다. GNINA v1.3.3을 ChEMBL 후보에서 시드로 뽑은 동일한 100개 화합물에 실행했습니다. 이 100개는 3D 구조 생성에 모두 성공했고, MMFF 매개변수를 모두 사용할 수 있었습니다.

| 설정 | 병렬 작업 | 100개 실행 시간 | 전체 1,813,583개 단순 환산 |
| --- | ---: | ---: | ---: |
| GNINA 기본 탐색, `exhaustiveness=8`, 자세 9개 | CPU 4 | 569초 | 119일 |
| 같은 GNINA 설정 | CPU 16 | 389초 | 82일 |
| 같은 GNINA 설정 | CPU 8 × 작업 2개 | 284초 | 60일 |
| 같은 GNINA 설정 | CPU 6 × 작업 3개 | 293초 | 61일 |
| GNINA 중간 탐색, `exhaustiveness=4`, 자세 3개 | CPU 8 × 작업 2개 | 208초 | 44일 |
| 같은 GNINA 중간 탐색 | CPU 2 × 작업 10개 | 137초 | 29일 |
| 같은 GNINA 중간 탐색 | CPU 1 × 작업 20개 | 142초 | 30일 |
| CNN 없는 초벌 Vina 탐색, `exhaustiveness=1`, 자세 1개 | CPU 2 × 작업 10개 | 53초 | 11일 |

전체 환산은 100개 표본의 선형 외삽입니다. 분자 크기, 실패·재시도, 준비·저장 시간과 장시간 운용을 반영한 보장 시간이 아닙니다. GPU 사용은 실행 중 변동이 컸으며, 단순히 GPU 작업 수를 늘린다고 처리량이 계속 늘지는 않았습니다. 중간 GNINA 설정에서 20개 동시 작업은 10개보다 빨라지지 않았습니다.

중간 GNINA 설정의 기준 리간드 재도킹 최고 자세 RMSD는 0.868 Å로, 기존 `exhaustiveness=8` 설정의 0.895 Å와 비슷했습니다. 반대로 빠른 초벌 `exhaustiveness=1`, 자세 1개 설정은 RMSD 2.428 Å였습니다. 중간 GNINA 점수 순위는 기본 설정과 Spearman ρ=0.859였고, CNN 없는 초벌 Vina 점수 순위와 GNINA 기본 점수 순위의 상관은 ρ=-0.152였습니다. 따라서 초벌 Vina 점수만으로 GNINA에 넘길 후보를 자르면 유효성 확인이 필요합니다.

100개 표본은 처리량과 설정 비교용이며 실험적 비활성 대조군이 없습니다. 이 결과로 가상 스크리닝의 hit rate나 농축 성능을 검증한 것은 아닙니다. 중간 설정은 단일 기준 리간드 재도킹은 통과했지만 더 넓은 검증이 남아 있습니다.

## 다음 단계

1. DPP-4 전체 ChEMBL 활성 자료를 모아 표적 특이적 QSAR/머신러닝 점수의 교차검증 성능을 평가합니다.
2. 모델이 충분한 일반화 성능을 보이는 경우 전체 181만 후보에 빠른 예측을 적용하고, 구조 다양성을 보존하는 후속 평가 규모를 정합니다. 성능이 부족하면 GNINA 전체 후보 실행과 장기 처리 비용을 비교해 범위를 결정합니다.
3. 후속 GNINA 실행은 처리량에 맞춰 작은 재시작 가능 배치로 저장하고, 점수·실패 ID·진행 수를 남깁니다.

현재는 전체 후보 목록과 100개 설정 비교까지 완료했습니다. 181만 개 GNINA 전체 실행은 아직 시작하지 않았습니다.

## 재현 방법

먼저 공식 파일을 다음 위치에 내려받고 체크섬을 확인합니다. 저장소 바깥의 로컬 캐시 위치는 예시이며 필요하면 바꿉니다.

```powershell
curl.exe -L --fail --retry 10 --retry-all-errors --continue-at - `
  -o C:\Users\DS\deep-learning\cache\chembl_37_chemreps.txt.gz `
  https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/chembl_37_chemreps.txt.gz
Get-FileHash C:\Users\DS\deep-learning\cache\chembl_37_chemreps.txt.gz -Algorithm SHA256
python experiment/03_screening_library/filter_full_chembl37.py `
  --input C:\Users\DS\deep-learning\cache\chembl_37_chemreps.txt.gz --workers 12 --chunk-size 5000
```

GNINA 설정 비교 표본은 다음처럼 준비하고, `full_catalog_docking_benchmark_summary.json`에 기록된 조건으로 실행했습니다.

```powershell
python experiment/03_screening_library/prepare_docking_benchmark.py
python experiment/03_screening_library/split_docking_benchmark.py
python experiment/03_screening_library/summarize_full_catalog_benchmark.py
```

GNINA 비교 실행은 Docker 이미지 `gnina/gnina:v1.3.3`, 수용체 `experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb`, 박스 기준 리간드 `2iit_872_reference.sdf`, 난수 시드 `20261216`, `--autobox_add 8`을 사용했습니다. 중간 설정은 각 분할 입력에 `--exhaustiveness 4 --num_modes 3 --device 0 --cpu 2 --cnn_scoring rescore`를 적용해 10개 컨테이너를 동시에 실행했습니다. 동일한 10개 입력에 `--cpu 1`을 적용한 20작업 비교도 수행했습니다. 컨테이너별 실제 명령·점수·출력은 `output/full_catalog_docking_benchmark_gnina_10way_part*` 및 `...gnina_20way_part*` 파일에 남아 있습니다.

## 주요 파일

- 전체 후보 풀(압축 표): `output/chembl37_full_catalog_prefiltered_candidates.csv.gz`
- 필터 기준과 통과·제외 수: `output/full_catalog_prefilter_summary.json`
- 전체 순회 스크립트: `filter_full_chembl37.py`
- 처리량·점수 비교 요약 및 화합물별 점수: `output/full_catalog_docking_benchmark_summary.json`, `output/full_catalog_docking_benchmark_scores.csv`
- 100개 표본 생성 스크립트와 입력: `prepare_docking_benchmark.py`, `output/full_catalog_docking_benchmark_100.sdf`
- 이전 1,000개 표본의 선정 기록과 파일: `output/screening_library_manifest.json`, `output/chembl37_dpp4_screening_library_1000.csv`, `.sdf`

## DPP-4 활성 자료 수집 및 QSAR 자료 구성

### 진행 이유

GNINA 병렬 벤치마크를 전체 1,813,583개 후보에 단순 외삽하면 약 29일이 필요했습니다. 전체 계산 전에 후보 우선순위를 세울 수 있는 DPP-4 표적 특이 QSAR 자료가 충분한지 확인해, 계산 자원에 맞는 후속 스크리닝 계획을 세우기 위해 ChEMBL 활성 자료를 수집했습니다. QSAR는 우선순위화 도구로 검증할 예정이며, GNINA 결합 점수나 실험 활성을 대신한다고 간주하지 않습니다.

### 자료 출처 및 선택 기준

- 출처: ChEMBL 37 API, 사람 DPP-4 표적 `CHEMBL284`
- 표준화된 기록(`standard_flag=1`), 잠재 중복이 아닌 기록(`potential_duplicate=0`), pChEMBL 값이 있는 기록을 조회했습니다.
- pChEMBL 6 이상 기록 4,123건과 6 미만 기록 809건을 따로 조회한 뒤 합쳤습니다. 양쪽에 기록이 존재하는 화합물이 있어 합계 행 수와 고유 화합물 수는 다릅니다.
- 분자 구조는 API 응답의 SMILES를 사용하고, 누락 구조는 ChEMBL 37 공식 chemreps 파일의 ID로 보완했습니다. chemreps 파일은 저장소 외부 캐시에서 읽습니다.
- QSAR 기준 자료는 정확한 IC50 기록(`standard_type=IC50`, `standard_relation==`, 유효성 경고 없음)을 대상으로 화합물별 pChEMBL 중앙값을 계산했습니다. 반복 측정의 중앙값 통합은 본 프로젝트의 자료 처리 선택입니다.
- 중앙값 pChEMBL 6은 자료를 나눠 살펴보기 위한 실무상 경계입니다. 그 아래 기록은 확정적인 비활성으로 해석하지 않습니다.

### 결과

| 항목 | 결과 |
| --- | ---: |
| pChEMBL ≥6 기록 | 4,123 |
| pChEMBL <6 기록 | 809 |
| 전체 활성 기록 | 4,932 |
| 고유 분자 ID | 4,421 |
| 구조가 연결된 고유 분자 ID | 4,417 |
| SMILES를 chemreps에서 보완한 ID 수 | 766 |
| 정확한 IC50 기반 고유 화합물 | 3,920 |
| 반복 IC50 측정이 있어 중앙값 통합한 화합물 | 232 |
| 고유 Murcko 골격 수 | 1,410 |
| 중앙값 pChEMBL ≥6 / <6 | 3,246 / 674 |

활성 자료는 QSAR 기준 모델을 학습하고 구조 계열 분할 검증을 시도할 수 있는 규모입니다. 다만 서로 다른 문헌과 assay의 기록이 섞여 있고, 3,920개 화합물이 독립적인 무작위 표본을 뜻하지는 않습니다. scaffold 분할 결과가 낮거나 불안정하면 전체 후보에 모델 점수를 적용하지 말고 GNINA 처리 규모를 다시 정해야 합니다.

### 산출물과 재현

- `input/chembl37_dpp4_pchembl_ge6_activities.json`: 강한 pChEMBL 구간의 ChEMBL API 응답
- `input/chembl37_dpp4_pchembl_lt6_activities.json`: 낮은 pChEMBL 구간의 ChEMBL API 응답
- `input/chembl37_dpp4_qsar_activity_dataset.csv`: SMILES와 원자료 활성 기록을 행 단위로 결합한 자료
- `input/chembl37_dpp4_ic50_compound_medians.csv`: IC50 자료를 화합물 단위로 통합한 QSAR 입력 후보
- `input/dpp4_qsar_dataset_summary.json`: 행·화합물·골격 개수와 pChEMBL 구간 요약
- `fetch_dpp4_activity_training_data.py`: ChEMBL API 자료 수집
- `prepare_dpp4_qsar_dataset.py`: 자료 결합, 구조 보완, IC50 중앙값 및 Murcko 골격 계산

```powershell
python experiment/03_screening_library/fetch_dpp4_activity_training_data.py
python experiment/03_screening_library/prepare_dpp4_qsar_dataset.py --chemreps C:\Users\DS\deep-learning\cache\chembl_37_chemreps.txt.gz
```

API 응답의 자료 버전과 조회 조건은 각 JSON 파일의 메타데이터에 기록됩니다. ChEMBL 자료 이용 시 저장소의 라이선스·출처 표기를 따르세요.

### QSAR 기준 모델 평가 결과

- 모델: RDKit Morgan 지문(radius 2, 2048 bit) 기반 `RandomForestRegressor` (500 trees, min_samples_leaf=2, max_features=0.5)
- 평가: Murcko scaffold 기준 5겹 GroupKFold. 비고리 화합물에는 개별 그룹 ID를 부여해 서로 다른 분자가 한 빈 scaffold 그룹으로 몰리지 않게 했습니다.
- 전체 out-of-fold 지표: MAE 0.6236, RMSE 0.8535, R² 0.4985. 각 fold의 학습 평균으로 예측한 기준선 MAE 평균은 0.9594였습니다.
- 겹별 결과는 `output/dpp4_qsar_scaffold_cv_summary.json`에, 화합물별 관측·예측값은 `output/dpp4_qsar_scaffold_cv_predictions.csv`에 저장했습니다.
- 그림: `output/figures/dpp4_qsar_scaffold_cv.png`(관측-예측 및 잔차), `output/figures/dpp4_qsar_fold_mae.png`(겹별 기준선 비교).
- 기준선보다 개선됐으나 외부 검증은 아닙니다. 서로 다른 문헌 assay를 통합했고, 새 화학 계열 예측은 불확실합니다. 이 모델을 사용하더라도 pChEMBL 추정값을 실험 활성으로 표현하지 않습니다.
- 그림 제작 지침 참고문헌: Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. arXiv:2609.00065. https://arxiv.org/abs/2609.00065

## QSAR 전체 후보 점수화 및 GNINA 우선순위군

ChEMBL 물리화학 필터 통과 후보 1,813,583개 전부를, ChEMBL DPP-4 IC50 3,920개로 재학습한 랜덤포레스트에 통과시켰습니다. 유효 SMILES 오류 없이 전부 예측했습니다. 전체 예측값 중앙값은 pChEMBL 6.248입니다. 반올림 전 float32 점수의 pChEMBL ≥6 / ≥7 개수는 1,209,561 / 136,901개이고, CSV 저장 점수(소수 넷째 자리) 기준 개수는 1,209,621 / 136,935개였습니다. 저장 시 경계 직하 60개와 34개가 각각 반올림으로 위 구간에 추가 포함됐습니다. GNINA 큐는 저장 점수 기준이므로 ≥7 경계에서 추가된 34개도 GNINA·ADMET 계산을 받았습니다. 이는 실패나 누락이 아니라 반올림 경계에 따른 과포함입니다. QSAR을 전체에 적용한 이유는 점수로 후속 계산 우선순위를 정하기 위해서입니다. 지문 기반 QSAR 추론은 GNINA처럼 각 구조의 3D 준비와 반복 도킹을 요구하지 않아 전체 라이브러리를 넓게 비교하는 1차 단계로 사용했습니다.

다음 GNINA 큐에는 저장 점수(소수 넷째 자리)가 pChEMBL ≥7인 후보를 포함했습니다. 이 값은 pChEMBL-IC50 변환상 약 100 nM 이하에 대응하는 **계산 자원 배분용 우선순위 기준**이지, 실험 활성 판정이나 탈락 기준이 아닙니다. 반올림 전 정확한 ≥7 개수는 136,901개였고, 경계 직하 34개가 반올림으로 함께 계산됐습니다. 이 과포함을 재현 가능하도록 `chembl37_dpp4_qsar_priority_queue_summary.json`에 기록했습니다. 내부 골격 분할 검증에서 이 경계의 정밀도는 83.7%, 재현율은 74.5%였으므로 검증 분할에서도 일부 양성 물질을 놓쳤습니다. 이 수치를 전체 ChEMBL 라이브러리의 성능으로 간주할 수 없으며, 학습 화합물 3,920개와 별도 화학공간 사이의 차이도 남습니다. 낮은 예측 점수 후보는 삭제하지 않고 전체 점수 파일에 보존했습니다.

### 낮은 QSAR 점수 후보를 놓칠 위험을 줄이는 후속 절차

현재 136,935개는 상세 계산을 먼저 수행한 우선순위군입니다. 이를 전체 탐색의 최종 범위로 간주하지 않습니다. 남은 후보는 아래 절차로 추가 검토합니다.

1. 전체 QSAR 점수와 scaffold 교차검증 예측을 보존하고, 점수 구간별 후보 수·골격 수·학습 자료와의 구조 유사도를 비교해 적용 가능 범위를 표시합니다. 학습 자료와 구조적으로 먼 후보는 낮은 점수여도 별도 불확실 후보로 표시합니다.
2. 우선순위군 결과를 정리한 뒤, pChEMBL 6–7 및 6 미만 구간에서 골격 다양성을 반영한 추가 패널을 선정합니다. 각 점수 구간의 층화 표본과 희귀 골격 후보를 포함하고, 표본 수·난수 시드·선정 규칙을 계산 전에 기록합니다.
3. 추가 패널에 동일한 GNINA 설정을 적용하고, 구간별 도킹 결과를 비교해 다음 배치를 넓힐지 결정합니다. 필요하면 ADMET 범위도 저점수 구간으로 확장합니다. 표본 결과를 전체 저점수군으로 일반화하지 않습니다.
4. 전수 계산을 하지 않은 범위는 최종 보고서에 명확히 씁니다. 현재 결론은 “전체 QSAR 점수화 후 상위 기준군을 상세 계산했다”이며, “pChEMBL 예측 7 미만은 비활성이라 제외했다”가 아닙니다.

| 항목 | 결과 |
| --- | ---: |
| 전체 점수화 후보 | 1,813,583 |
| pChEMBL 예측 중앙값 | 6.248 |
| 반올림 전 pChEMBL ≥6 개수 | 1,209,561 |
| 저장 점수 ≥6 개수 | 1,209,621 |
| ≥6 반올림 경계 추가 포함 | 60 |
| 저장 점수 ≥6 개수 | 1,209,621 |
| 반올림 전 pChEMBL ≥7 개수 | 136,901 |
| **저장 점수 ≥7 기준 GNINA 우선순위 큐** | **136,935 (7.55%)** |
| 반올림 경계 직하에서 추가 포함 | 34 |
| 우선순위군 내 Murcko 골격 | 71,385 |
| 우선순위군 GNINA 선형 처리시간 추정 | 약 3.30일* |

*상위 점수 100개를 GNINA 10-way로 실행한 실제 파일럿 시간(208.44초)을 136,935개에 선형 외삽한 값입니다. 분자별 크기·유연성·도킹 실패와 장시간 실행 효과를 반영하지 않은 참고치입니다.

구조 준비 파일럿에서는 100/100개가 ETKDGv3 3D 생성과 MMFF 최적화를 마쳤고, 수정 후 ID와 QSAR 점수가 SDF 속성에 보존되는 것을 확인했습니다. GNINA는 100개 모두 3개 pose를 반환했습니다. 처음 파일럿에서는 직렬화 시 속성이 보존되지 않는 문제를 발견해 사용하지 않고, `AllProps` 저장 방식으로 고친 뒤 다시 실행했습니다.

- 전체 QSAR 점수: `output/chembl37_full_catalog_dpp4_qsar_scored.csv.gz`
- 전체 점수 요약: `output/chembl37_full_catalog_dpp4_qsar_scoring_summary.json`
- pChEMBL ≥7 GNINA 큐: `output/chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz`
- 선별 기준/내부 검증/시간 추정: `output/chembl37_dpp4_qsar_priority_queue_summary.json`
- 전체 점수 분포 그림: `output/figures/dpp4_full_library_qsar_scores.png`
- GNINA 점수 추출은 pose별 `CNN_VS`를 우선 지표로 사용하되, 모델 점수임을 명시합니다. 실험 결합력이나 효능으로 해석하지 않습니다.

재현 스크립트는 `score_full_library_with_dpp4_qsar.py`, `select_dpp4_qsar_priority_queue.py`, `prepare_dpp4_gnina_queue.py`, `run_dpp4_gnina_queue.py`, `summarize_dpp4_gnina_queue.py`입니다.

## GNINA 전체 도킹 결과

| 항목 | 결과 |
| --- | ---: |
| QSAR 우선순위군 | 136,935개 |
| 3D 준비 성공 | 136,867개 |
| 본 도킹 완료 | 136,867개 |
| 도킹 자세 | 410,601개(화합물당 3개) |
| 실행 청크 | 137/137, 실패·미완료 0개 |
| 실행 시간 | 43.38시간 |
| 3D 복구 후 별도 도킹 | 15개, 자세 45개 |
| 3D 미복구로 도킹 제외 | 53개 |

GNINA 설정: v1.3.3, 10개 병렬 작업, 작업당 CPU 2개, exhaustiveness 4, 최대 자세 3개, CNN rescore. 우선순위군 136,935개 중 136,867개는 본 도킹에서 모두 점수를 얻었습니다. 3D 재시도로 복구한 15개도 별도 실행에서 점수화했습니다. 미복구 53개는 기술적 준비 실패이며 활성 여부를 뜻하지 않습니다.

CNN_VS를 자세 간 우선순위 점수로 사용했습니다. 이는 모델 예측값이며 실험 결합력 측정치가 아닙니다.

- 전체 점수표: output/dpp4_gnina_queue/qsar_ge7_full/gnina_compound_scores.csv
- 전체 실행·점수 요약: output/dpp4_gnina_queue/qsar_ge7_full/gnina_run_summary.json, gnina_score_summary.json
- 복구 분자 점수표: output/dpp4_gnina_queue/qsar_ge7_recovered/gnina_compound_scores.csv
- 3D 재시도 결과: output/dpp4_gnina_queue/qsar_ge7_full_retry/retry_results.csv, retry_summary.json
- 재현 스크립트: run_dpp4_gnina_queue.py, summarize_dpp4_gnina_queue.py, retry_failed_dpp4_3d.py

청크별 원시 SDF와 로그는 용량이 커 Git에 넣지 않습니다. 통합 점수표와 실행 요약은 이 폴더에 보존합니다.

## ADMET 통합 결과와 저점수 확장 패널

ADMET-AI 2.0.1로 QSAR 우선순위군 136,935개를 CPU에서 계산했습니다. 동일 SMILES 1건은 구조별 1회 예측 후 ID에 연결했으며, 예측 누락과 실행 오류는 없었습니다. 실행 시간은 2,844.65초(약 47분 25초)이고, 모델·물성 출력은 52개입니다. 모든 값은 모델 예측입니다.

QSAR·GNINA·ADMET을 ChEMBL ID 기준으로 병합했습니다. ADMET은 136,935개 모두 연결됐고, GNINA는 136,882개에 점수가 있습니다. 미복구 3D 구조 53개는 누락/실패 상태로 남겼으며 비활성으로 처리하지 않았습니다. 여섯 ADMET 분류 점수(AMES, Carcinogens, ClinTox, DILI, hERG, Skin Reaction) 중 하나 이상이 0.8 이상인 후보가 113,495개였지만, 이는 검토 표식일 뿐 검증된 안전 기준이나 자동 제외 조건이 아닙니다.

- 통합 전체표: `output/dpp4_integrated_priority_results.csv.gz`
- GNINA 점수 상위 100개 검토표(최종 후보 확정 아님): `output/dpp4_top100_gnina_review.csv`
- 실행 요약: `output/dpp4_integrated_screening_summary.json`
- 결과 그림: `output/figures/dpp4_integrated_priority_results.png`
- 재현 스크립트: `integrate_dpp4_screening_results.py`

QSAR 기준 미만에서 놓칠 후보가 있는지 확인하기 위해 900개 탐색 패널을 별도로 선정했습니다. pChEMBL 6–7, 5–6, 5 미만에서 각각 300개를 뽑고, 각 구간의 예측 점수 사분위에 나누어 배정했습니다. 표본 안에서는 Murcko 골격이 겹치지 않도록 우선 선정하고, 고정 난수 시드 `20261219`를 사용했습니다. 각 구간 원래 후보는 각각 1,072,686개, 584,295개, 19,667개입니다. 이 패널은 전체 저점수 후보를 대표하는 표본이 아니며, 탈락 후보의 활성을 추정하지 않습니다.

패널의 3D 구조 897개가 생성됐고 3개는 실패로 기록했습니다. 성공한 897개는 기존과 같은 GNINA 설정으로 모두 점수화되어 2,691개 자세를 얻었습니다(9/9 청크, 약 22분 10초). ADMET-AI도 900개 전부 예측해 누락이 없습니다. 3D 실패 3개는 구조·입체화학을 보존하는 ETKDG 재시도 세 가지로 추가 확인했지만 복구되지 않아 도킹 점수가 없습니다. 비활성으로 해석하지 않습니다.

| QSAR 예측 구간 | 패널 수 | 골격 수 | GNINA 중앙값 | GNINA 95백분위 | 기존 우선순위군 95백분위 초과 |
| --- | ---: | ---: | ---: | ---: | ---: |
| <5 | 300 | 258 | 3.764 | 5.717 | 5 |
| 5–6 | 300 | 284 | 4.228 | 5.893 | 7 |
| 6–7 | 300 | 299 | 4.029 | 6.031 | 13 |

기존 우선순위군 GNINA CNN_VS 95백분위는 6.150입니다. 저점수 탐색 표본 중 25개가 이 값을 넘었습니다(각 구간 5, 7, 13개). 이는 QSAR 점수가 낮은 구간에도 도킹 모델 점수가 높은 구조가 있음을 보여주는 탐색 신호입니다. 패널은 전체 저점수 화학공간을 대표하도록 확률 표집한 것이 아니므로, 이 비율을 나머지 후보에 일반화하지 않습니다. GNINA 점수도 실험 결합력은 아닙니다.

- 패널 통합 결과: `output/dpp4_low_qsar_expansion_integrated.csv.gz`
- 기존 우선순위군 95백분위 초과 검토 목록: `output/dpp4_low_qsar_gnina_above_priority_p95_review.csv` (최종 후보 확정 아님)
- 결과 요약: `output/dpp4_low_qsar_expansion_summary.json`
- 비교 그림: `output/figures/dpp4_low_qsar_expansion.png`
- ADMET 결과·실행 정보: `output/admet_low_score_panel/admet_ai_predictions.csv.gz`, `output/admet_low_score_panel/admet_run_manifest.json`
- 재현 스크립트: `select_dpp4_low_qsar_expansion_panel.py`, `prepare_dpp4_gnina_queue.py`, `run_dpp4_gnina_queue.py`, `summarize_dpp4_gnina_queue.py`, `run_dpp4_admet_screen.py`, `integrate_dpp4_expansion_results.py`.

전체 계산 ID 대조, 실패·누락 수, QSAR 경계 반올림을 점검한 기록은 `output/dpp4_calculation_audit.json`이며 `audit_dpp4_calculations.py`로 재생성할 수 있습니다. 우선순위군 53개와 저점수 확장 패널 3개는 각각 같은 세 가지 구조 보존 재시도 후에도 복구되지 않았습니다. 실패 원인은 계산 입력 구조 생성 단계이며, 이 분자들을 비활성으로 분류하지 않았습니다.

## 후보 우선 검토 목록

- 연합 점수를 임의로 만들지 않고, QSAR 우선순위군과 저점수 확장 패널을 구분해 10개를 우선 검토용으로 선정했습니다. 우선순위군 6개는 상위 100개 중 GNINA CNN_VS가 높고 ADMET 검토 플래그 1개 이하, 구조 경고 1개 이하인 물질에서 골격 중복을 피해 고르고, 확장 패널 4개는 우선순위군 CNN_VS 95백분위(6.1504)를 넘은 25개 중 같은 플래그/골격 조건으로 고르고 우선순위군과 중복되지 않는 골격을 선택했습니다.
- 후보 목록: `experiment/03_screening_library/output/dpp4_shortlist_review_10.csv`. 구조 그림: `experiment/03_screening_library/output/figures/dpp4_shortlist_structures.png`. 점수 비교 그림: `experiment/03_screening_library/output/figures/dpp4_shortlist_score_landscape.png`.
- 이는 후보를 사람이 다음 단계에서 살펴볼 목록이며, 실험적 활성 증명이 아닙니다. GNINA CNN_VS, QSAR pChEMBL, ADMET 예측값은 각기 서로 다른 목적과 스케일을 가지므로 하나의 합성 점수로 연결하지 않았습니다. ADMET 플래그는 검토 표시이며 안전성 실험을 대신하지 않습니다.


## 도킹 포즈 및 ChEMBL 활성 기록 점검

- 후보 10개의 GNINA 최고 CNN_VS 포즈를 추출해 활성부위 잔기와의 최소 거리를 계산했고, ChEMBL 37에서 사람 DPP-4(CHEMBL284) 활성 데이터를 조회했습니다. 후보 모두 인간 DPP-4 활성 기록이 조회되지 않아, 이를 비활성으로 해석하지 않았습니다.
- 방법·해석·수치 표·참고자료는 [`POSE_REVIEW.md`](POSE_REVIEW.md)에, 원시 결과는 `output/dpp4_shortlist_pose_review.csv`, `output/dpp4_shortlist_residue_contacts.csv`, `output/dpp4_shortlist_chembl_activity_crosscheck.csv`에 있습니다.
- 접촉 히트맵: `output/figures/dpp4_shortlist_pose_contact_heatmap.png`; 선정 포즈: `output/dpp4_shortlist_best_poses.sdf`; 재현 코드: `analyze_dpp4_shortlist_poses.py`.
- N/O/S 원자 사이 거리를 극성 접촉 참고로만 사용했고, 수소결합으로 확정하지 않았습니다. 도킹 자세는 예측 결과이므로 실험적 억제 증거가 아닙니다.


## QSAR 학습 중첩 및 적용 범위 감사

- QSAR 학습 3,920개 중 435개가 필터 통과 풀에 남아 있었으며, 모두 측정 median pChEMBL <6입니다. 5개는 반올림 QSAR 우선위 큐에 들어가 GNINA·ADMET를 수행했지만, 새 스크리닝 후보 집계에서는 분리했습니다. 이들을 비활성으로 해석하지 않고 원시 계산을 보존합니다.
- 학습 ID를 제외한 우선위 큐는 136,930개이며, GNINA 136,877개 점수 여부와 ADMET 136,930개의 계산 완료를 확인했습니다. 53개는 3D 구조 생성 미복구로 남아 있습니다.
- 후보 10개 중 5개는 학습 자료와 Morgan Tanimoto 0.85 이상, 5개는 0.32 이하였습니다. 유사도는 구조 유사를 설명할 뿐, 보증된 예측 신뢰도 임계값은 아닙니다.
- 요약: [`CANDIDATE_SELECTION.md`](CANDIDATE_SELECTION.md); 감사 JSON: `output/dpp4_qsar_applicability_and_leakage_audit.json`; 학습 중첩 CSV: `output/dpp4_training_overlap_in_screening.csv`; 재현 코드: `audit_dpp4_qsar_applicability.py`.


- 최종 역할별 후보 CSV에 포즈 모드 일관성을 추가했습니다. CHEMBL1185114는 GNINA 3개 포즈 모두 Glu205/Glu206/Ser630에 근접했고, CHEMBL5013572는 대체 포즈 2개가 탑 포즈에서 10 Å 가량 벗어났습니다. 독립 실행 또는 실험 결합 안정성은 아닙니다. 세부사항은 [`CANDIDATE_SELECTION.md`](CANDIDATE_SELECTION.md)를 참고하세요.
- 결과: `output/dpp4_candidate_pose_robustness.csv`, `output/dpp4_candidate_pose_modes.csv`, `output/figures/dpp4_candidate_pose_robustness.png`; 재현 코드: `analyze_dpp4_pose_robustness.py`.


## 보고서용 단계별 퍼널 그림 (2026-12-21)

- 보고서 3절에 쓰는 단계별 후보 수 그림을 미리 생성해 보관합니다. 보고서 작성 모델이 매번 새로 그리지 않고 이 파일을 그대로 불러 쓰도록 `skill/SKILL.md`에 지정했습니다.
- 막대 길이가 실제 통과 수에 비례하도록 **로그 눈금 가로 막대그래프**로 그렸고, 각 막대 끝 바깥에 실제 수치와 3D 미복구 건수를 라벨로 표시했습니다. 상자를 이어 붙인 장식 도식은 사용하지 않았습니다.
- 본류(ChEMBL 전체 스크리닝), 분기 1(QSAR 저점수 확장), 분기 2(REINVENT 구조 생성)를 색과 소제목으로 구분했습니다. 색은 색각 이상 친화적인 3색으로 제한했습니다.
- 그림에 쓴 수치는 새로 계산하지 않고 아래 기존 결과 파일에서 가져왔습니다.
  - 등록 분자 2,921,148 / 구조 확보 2,897,819 / 필터 통과 1,813,583: 이 문서 13행, 32행
  - 우선순위군 136,935 / GNINA 136,882 / 미복구 53: `output/dpp4_calculation_audit.json`
  - 저점수 패널 900 / 897 / p95 초과 25: `output/dpp4_low_qsar_expansion_summary.json`
  - REINVENT 2,494 / 1,751 / 1,745 / 검토 11 / 신규 골격 799: `experiment/04_reinvent/output/dpp4_reinvent_generation_summary.json`, `dpp4_reinvent_integrated_summary.json`
  - 역할별 후보 풀 10 / 집중 비교 5: `output/dpp4_shortlist_review_10.csv`, `output/dpp4_candidate_followup_tiers.csv`
- 결과: `output/figures/dpp4_screening_funnel.png`; 재현 코드: `make_dpp4_funnel_figure.py` (의존성: matplotlib, 한글 글꼴 Noto Sans CJK KR 등).

## 보고서용 사전 생성 그림 추가 (2026-12-21)

작성 모델이 보고서 작성 중에 직접 그린 그림에서 글자 겹침, 축 범위 오류, 구조와 캡션 겹침이 반복해서 나왔습니다. 그래서 보고서에 쓰는 그림을 모두 미리 생성해 보관하고, `skill/SKILL.md`에서 작성 모델이 그림을 새로 그리지 않도록 규정했습니다.

### 후보 구조 패널

- 결과: `output/figures/dpp4_candidate_structures.png`, 재현 코드: `make_candidate_structure_panel.py`
- 집중 비교 5개를 3열×2행으로 배치하고, 각 구조 아래에 ChEMBL ID와 역할을 달았습니다. 캡션과 겹치지 않도록 아래 여백을 확보했습니다.
- RDKit 기본 2D 좌표는 CHEMBL1649911처럼 고리가 많은 구조에서 원자가 겹치게 나오므로 `rdCoordGen.AddCoords`로 좌표를 다시 생성했습니다.
- 구조와 역할의 출처는 `output/dpp4_candidate_followup_tiers.csv`, SMILES는 `output/dpp4_shortlist_review_10.csv`입니다. 점수는 그림에 넣지 않고 본문 표에만 둡니다.

### 저 QSAR 확장 패널 그림

- 결과: `output/figures/dpp4_low_qsar_panel.png`, 재현 코드: `make_low_qsar_panel_figure.py`
- 한 가지 질문만 다룹니다. "QSAR 점수가 낮은 구간에서도 도킹 점수가 높은 물질이 나왔는가?"
- 왼쪽: 구간별로 우선순위군 GNINA 95백분위(6.150)를 넘은 물질 수. QSAR <5에서 5개(도킹 300개 중), 5–6에서 7개(300개 중), 6–7에서 13개(297개 중)입니다.
- 오른쪽: 구간별 CNN_VS 분포 상자그림과 개별 점, 그리고 95백분위 기준선.
- 수치 출처는 `output/dpp4_low_qsar_expansion_summary.json`과 `output/dpp4_low_qsar_expansion_integrated.csv.gz`이며 새로 계산하지 않았습니다.
- 이 패널은 구조 다양성을 고려해 구간별 300개씩 뽑은 탐색 표본이며, 전체 저점수군 1,676,648개를 대표하지 않습니다.
