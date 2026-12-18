# ChEMBL 전체 구조 기반 DPP-4 스크리닝 후보 구성 및 처리량 점검

## 단계의 목적과 현재 결론

앞서 만든 1,000개 목록은 6,000개 표본에서 추린 초기 실행용 목록이었습니다. 전체 ChEMBL을 대표하지 않으므로, 이번에는 ChEMBL 37의 구조 자료를 모두 순회해 저비용 구조·물성 기준을 적용했습니다. 그 결과 **1,813,583개**가 다음 단계의 후보 풀에 남았습니다.

이 숫자는 도킹을 통과한 화합물 수나 활성 후보 수가 아닙니다. 이후 전체 후보를 DPP-4 QSAR로 점수화했고, 예측 pChEMBL ≥7인 136,935개를 GNINA 우선순위군으로 정했습니다. 이 중 136,867개는 3D 구조를 준비해 전체 GNINA 계산을 진행 중입니다. 현재 도킹 진행과 잔여 시간은 아래 최신 스냅샷을 참조하십시오. 예측값은 실험 활성 측정치가 아닙니다.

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

ChEMBL 물리화학 필터 통과 후보 1,813,583개 전부를, ChEMBL DPP-4 IC50 3,920개로 재학습한 랜덤포레스트에 통과시켰습니다. 유효 SMILES 오류 없이 전부 예측했습니다. 전체 예측값 중앙값은 pChEMBL 6.248이며, pChEMBL ≥6 예측은 1,209,561개, ≥7 예측은 136,935개였습니다.

다음 GNINA 큐에는 예측 pChEMBL ≥7인 후보를 모두 포함했습니다. 이 값은 대략 IC50 100 nM 이하에 해당하는 예측 우선순위 기준입니다. 내부 골격 분할 검증에서 이 경계의 정밀도는 83.7%, 재현율은 74.5%였으므로 일부 실제 고활성 구조를 놓칠 수 있고, 전체 라이브러리에서 성능이 동일하다고 보장할 수 없습니다. 낮은 예측 점수 후보도 삭제하지 않고 전체 점수 파일에 보존했습니다.

| 항목 | 결과 |
| --- | ---: |
| 전체 점수화 후보 | 1,813,583 |
| pChEMBL 예측 중앙값 | 6.248 |
| 예측 pChEMBL ≥6 | 1,209,561 |
| **예측 pChEMBL ≥7 GNINA 우선순위군** | **136,935 (7.55%)** |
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

## 전체 GNINA 처리 진행 상태 (2026-12-16)

- 우선순위 큐 136,935개 중 RDKit ETKDGv3로 3D 좌표를 만든 구조는 136,867개입니다. 68개는 embedding에 실패해 ID와 큐 순위를 manifest에 기록했습니다. 성공 구조 중 136,865개는 MMFF 최적화했고, 2개는 MMFF parameter를 사용할 수 없어 최적화 없이 보존했습니다.
- GNINA 중간 설정은 10개 컨테이너 병렬, 각 CPU 2개, exhaustiveness 4, 최대 pose 3개, CNN rescore입니다. 상위 100개 파일럿에서 이 설정을 확인한 뒤 큐 전체 계산을 시작했습니다.
- 현재 137개 입력 청크 중 앞의 40개(40,000개 입력)에 대해 출력 분자 ID를 확인했습니다. 청크 41–50은 컨테이너 10개가 실행 중이며, 완료 후 남은 청크를 같은 설정으로 처리하도록 재개 가능한 관리자를 백그라운드에서 실행 중입니다.
- 장기 실행은 청크별 SDF에 GNINA pose와 점수를 저장합니다. 원시 SDF·로그는 용량 때문에 Git에서 제외하고, 화합물별 통합 점수표·요약 통계·실패 ID를 최종 산출물로 저장할 계획입니다. 현재 전체 GNINA 점수 취합은 완료 전입니다.
- 실행 관리자 진행표는 `output/dpp4_gnina_queue/qsar_ge7_full/gnina_progress.json`, 입력 준비 manifest는 `preparation_manifest.json`, 표준 출력·오류 기록은 `controller_stdout.log`, `controller_stderr.log`에 기록됩니다. `run_dpp4_gnina_queue.py`를 다시 실행하면 이미 출력에 모든 입력 ID가 있는 청크는 건너뜁니다.

### GNINA 전체 도킹의 실측 처리시간 추정 (2026-12-16 17:43 KST)

- 입력 준비 성공 136,867개 중 앞의 40개 청크에서 39,980개 ID의 점수 출력이 확인됐습니다. 실행 중인 10개 청크에서는 컨테이너 시작 후 3시간 17분 동안 7,035개 화합물의 pose가 확인됐습니다.
- 이 구간 처리량은 초당 약 0.595개입니다. 준비된 미처리 후보 89,852개를 같은 속도로 계산하면 약 42시간이 더 필요합니다. 분자별 도킹 시간 차이를 고려한 계획 범위는 약 35–49시간(약 1.5–2일)입니다.
- 이 값은 현재 10-way GNINA 설정에서 관찰한 중간 처리량 외삽입니다. 통계적 신뢰구간이나 보장된 종료 시각은 아닙니다. 긴 분자·유연한 분자의 비중, 작업 중단, 장비 사용률에 따라 달라질 수 있습니다.
- 산출 스냅샷: `output/dpp4_gnina_queue/qsar_ge7_full_runtime_estimate.json`. 전체 3D 실패 재시도에서 복구된 물질이 있으면 별도 소규모 도킹으로 추가할 계획입니다.

최신 진행 스냅샷(2026-12-16 17:48 KST): 완료 청크의 ID 확인 39,980개, 실행 중 청크에서 pose가 하나 이상 생성된 ID 7,174개, 준비된 미처리 89,713개입니다. 실제 활성 작업 시작 뒤 관측 속도(초당 0.592개)로 계산한 잔여 시간은 약 42.1시간입니다. 처리량이 관측 평균보다 20% 빠르거나 느린 경우를 계획 범위로 두면 약 35–53시간(1.5–2.2일)입니다. 기존 17:43 스냅샷을 이 값으로 갱신했습니다.

### 최신 실행 상태 (2026-12-16 18:29 KST)

- GNINA 청크 1–40은 39,980개 ID를 확인해 완료했습니다. 청크 41–50의 10개 GNINA 컨테이너가 실행 중이며, 활성 출력 SDF에서 현재까지 읽힌 ID 8,448개는 파일 기록 중의 잠정 하한입니다.
- 현재 출력 기준 pose가 확인된 ID는 48,428개(완료 청크 39,980 + 활성 청크 8,448)이며, 준비된 후보 중 아직 pose가 확인되지 않은 수는 88,439개입니다. 활성 SDF는 기록 중이므로 청크 완료 후 ID 검증이 필요합니다.
- 생산 배치 전체 경과 처리량 외삽은 잔여 약 42시간입니다. 최근 처리량 변동까지 감안한 실무 계획은 약 42–48시간이며, 장기 평균 대비 ±20% 범위는 약 35–53시간입니다. 종료 시각 보장은 아닙니다. 스냅샷 파일: `output/dpp4_gnina_queue/qsar_ge7_full_runtime_estimate.json`.
- 3D 복구는 68개 중 59개 처리, 14개 복구, 45개 미복구, 9개 대기입니다. 복구 분자 별도 도킹 관리자는 재시도 완료 요약을 기다리고 있습니다.

### 최신 처리 상태 (2026-12-16 19:32 KST)

- 전체 GNINA: 완료 확인 50/137개 청크, 49,976개 분자 ID. 청크 51–60은 10개 컨테이너에서 계산 중이며, 부분 출력에서 추가 289개 ID가 확인되었습니다. 활성 청크의 ID 수는 파일 기록 중이므로 확정치가 아닙니다.
- 준비 후보 중 아직 pose가 확인되지 않은 수는 현재 86,602개입니다. 전체 배치 평균 처리량 기준 예상 잔여는 약 42.5시간이며, 최근 한 시간 속도가 유지되면 약 47시간입니다. 계획 범위는 평균 대비 ±20%인 약 35–53시간입니다.
- 3D 재시도는 68개 모두 완료했습니다. 15개를 복구했고, 53개는 서로 다른 세 ETKDGv3 설정에서도 3D 생성에 실패했습니다. 이들은 기술적 구조 준비 실패이며 비활성 판정이 아닙니다.
- 복구한 15개는 별도 GNINA 계산을 완료해 총 45개 자세(화합물당 3개)를 얻었습니다. 후보별 점수는 `output/dpp4_gnina_queue/qsar_ge7_recovered/gnina_compound_scores.csv`, 요약은 `gnina_score_summary.json`에 있습니다. CNN_VS는 예측 점수이며 실험 결합력 측정값이 아닙니다.
- 재시도 요약 단계의 ID 누락 오류는 코드에서 정규화 처리했고, 이미 끝난 구조 계산을 다시 돌리지 않고 CSV·JSON·SDF 결과를 생성했습니다. 전체 기록은 `output/dpp4_gnina_queue/qsar_ge7_full_retry/`에 있습니다.

최신 확인(2026-12-16 20:23 KST): GNINA 완료 청크는 50/137개(49,976개 ID)입니다. 청크 51–60의 컨테이너 10개가 실행 중이며 활성 SDF에서 2,137개 ID가 현재까지 읽힙니다(잠정). 전체 pose 확인 ID는 52,113개, 준비된 미처리 후보는 84,754개입니다. 현재 누적 처리량 기준 약 41.5시간, 계획 범위 약 34.6–51.9시간 남았습니다. 3D 재시도는 68개 중 15개 복구, 53개 미복구로 완료됐고 복구한 15개는 별도 GNINA에서 45 pose를 얻었습니다.
최신 진행 확인(2026-12-16 23:26 KST): 완료 청크 50/137개(49,976개 ID)이며, 51–60번 10개 청크가 실행 중입니다. 활성 출력에서 현재까지 읽힌 추가 ID는 8,445개(청크 완료 전 잠정치)입니다. pose 확인 ID는 총 58,421개, 준비된 미처리 후보는 78,446개입니다. 누적 처리량 기준 남은 시간 약 38.2시간, 처리량 ±20% 계획 범위 약 31.9–47.8시간입니다. 3D 재시도 결과는 15개 복구·53개 미복구이며, 복구 15개 별도 도킹은 45개 pose로 완료했습니다.
최신 진행 확인(2026-12-17 04:23 KST): GNINA 완료 청크는 60/137개이며, 완료 입력 ID는 59,969개입니다. 청크 61–70의 10개 컨테이너가 실행 중이고, 활성 SDF에서 8,711개 ID가 현재까지 읽힙니다(청크 완료 전 잠정치). pose 확인 ID 합계는 68,680개, 준비된 미처리 후보는 68,187개입니다. 누적 처리량 기준 잔여 시간은 약 33.1시간, 처리량 ±20% 계획 범위는 약 27.6–41.4시간입니다. 3D 복구 및 15개 별도 도킹 결과는 이전과 같습니다.
최신 진행 확인(2026-12-17 15:03 KST): GNINA 완료 청크는 90/137개이며, 청크 1–90의 입력 ID 90,000개를 확인했습니다. 청크 91–100의 10개 컨테이너가 실행 중이고 활성 SDF에서 1,443개 ID가 현재까지 읽힙니다(잠정). pose 확인 ID는 총 91,443개, 준비된 미처리 후보는 45,424개입니다. 누적 처리량 기준 잔여 시간은 약 21.7시간, 처리량 ±20% 계획 범위는 약 18.1–27.1시간입니다. 3D 복구는 15개 성공·53개 미복구, 복구 분자의 별도 도킹은 45개 pose로 완료된 상태입니다.

?? GNINA ??(2026-12-19 00:35 KST): ?? 137/137 ?? ??, 136,867? ?? ??? ?? ?????? ??? ???? 0????. ? 410,601 pose(? ??? 3?)? ???? GNINA ?? ??/???? ????. ?? ??? ? 43.38?????. 3D ?? 15?? ?? ???? 45 pose? ????? ? ?? ???? ? 136,882? ???, 410,646 pose? ???????. 53?? 3D ?? ???? ???? ????? ????? ???? ????. ???? ??? `qsar_ge7_full/gnina_compound_scores.csv`? ?? JSON? ???????. ?? ??? ???QSAR??? ??? ?? ???? ADMET-AI? ???? ????.
