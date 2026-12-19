# REINVENT 구조 생성 및 후속 가상 스크리닝

## 목표와 범위

기존 DPP-4 우선 후보를 바탕으로 REINVENT Mol2Mol 유사체를 만들고, 독립 de novo 생성으로 화학공간을 추가 탐색한다. 생성 구조는 활성 물질로 간주하지 않는다. 이 단계의 범위는 분자 구조 생성과 계산 모델 기반 가상 평가다.

## 생성기와 설정

- REINVENT 4.8.24, 저장소 커밋 `98816bf`, Python 3.11.18, PyTorch 2.12.0+cu126, CUDA 사용 가능 GPU NVIDIA RTX 4060 (8 GB).
- Mol2Mol: 공식 `mol2mol_medium_similarity.prior`; 기존 계산 후보 상위 10개를 입력으로 사용하고, 각 시드당 100개를 요청했다(최대 요청 1,000). seed 20261221. 실행 로그에서 유효 SMILES 553개, sanitize 실패 447개로 기록됐다. 모델이 무작위 SMILES 증강으로 학습되지 않아 설정의 `randomize_smiles=true`는 실행 시 자동으로 꺼졌다는 경고가 남았다.
- de novo Reinvent: 공식 `reinvent_pubchem.prior`; 2,000개 요청, seed 20261220. 59개 sanitize 실패 후 1,941개 유효 출력.
- 공식 prior는 REINVENT4가 연결한 [Zenodo priors record](https://zenodo.org/records/20701824)와 [Mol2Mol prior record](https://zenodo.org/records/15641297)에서 받았다. 실행 중 사용한 prior 파일은 프로젝트 저장소에 포함하지 않으며, 다운로드 URL·파일명·크기는 이 기록에 보존한다.
- Mol2Mol 입력 후보 중 CHEMBL1739111 sulfoxide 표기 하나가 모델 vocabulary에 없어, 동일한 중성 sulfoxide 결합 그래프를 나타내는 지원 SMILES 표기 `S(C)=O`로 바꿔 생성기에 전달했다. 원래 ChEMBL 구조와 원본 shortlist는 수정하지 않았다.

## 생성물 처리 및 점수화

- REINVENT 출력 SMILES를 RDKit으로 파싱하고 isomeric canonical SMILES로 정규화했다. 생성 목록에서 중복·잘못된 SMILES를 점검했다.
- 기존 스크리닝 후보 풀, DPP-4 QSAR 학습 구조, 입력 시드와 canonical 구조가 정확히 같은 분자는 구분했다. “신규”는 이 프로젝트의 비교 집합에서 exact match가 없다는 뜻일 뿐, 공개 화학공간 전체의 신규성·특허성은 뜻하지 않는다.
- 기존 풀과 동일한 저비용 조건(MW 200–500 Da, RDKit Crippen logP -1–5, Lipinski 위반 0)을 통과한 프로젝트 내 비동일 구조에 기존 QSAR 모델(Morgan radius 2, 2048 bit; RandomForest 500 trees, min_samples_leaf 2, max_features 0.5)을 적용했다. 생성 분자에 대한 QSAR는 적용 영역 밖 외삽일 수 있으므로 결과는 가설 생성용 순위 신호다.
- 통과 구조에 ADMET-AI 2.0.1과 GNINA v1.3.3을 적용했다. 각 모델 결과는 별도 축으로 제시하며, 임의 합성 점수로 합치지 않는다. 점수 임계값은 실험 활성 판정 기준이 아니다.
- 3D 생성 실패는 결정적 시드를 바꾼 ETKDGv3 3회 재시도(마지막은 random coordinates)만 허용한다. 입체화학이 포함된 canonical SMILES 동일성 검사를 통과한 구조만 채택하고, MMFF가 지원될 때만 최적화한다. 실패 구조는 미복구로 기록하고 도킹하지 않는다.

## 현재 수행 결과

- de novo에서 유효 구조 1,941개, Mol2Mol에서 553개로 총 2,494개의 유효 생성 구조를 얻었다. 생성 원본 중 ChEMBL 스크리닝 풀과 exact match 140개, DPP-4 학습자료와 2개, seed와 2개가 확인됐다. 중복 가능성이 교차할 수 있어 이 수를 단순 합산해 제외 수로 쓰지 않고, 전체 구조 기준 결과는 아래 고유 구조 수로 보고한다.
- 동일 분자량·logP·Lipinski 기준 통과는 1,893개였으며, 프로젝트 내 비교자료·seed와 exact match가 없는 통과 구조는 1,751개다. 이 중 QSAR 예측 pChEMBL ≥7은 185개다. 이는 우선 검토 신호이며 활성 판정이 아니다.
- 해당 1,751개 중 799개가 이 프로젝트의 ChEMBL 스크리닝 풀에서 찾지 못한 Murcko 골격을 가졌다(비고리 구조 36개는 골격 비교에서 별도 취급). 이 수치는 프로젝트에서 필터링해 사용한 ChEMBL pool 대비 scaffold 차이를 뜻하며, 전체 공개 화학공간의 신규성이나 특허성을 보증하지 않는다.
- QSAR 학습 구조와 최대 Morgan Tanimoto ≥0.85인 통과 구조는 3개뿐이다. 낮은 유사도는 신규성 증명이 아니라 QSAR 외삽 불확실성의 신호로 함께 해석한다.
- 3D 준비 1,751개 중 최초 1,743개 성공, 8개 실패. 구조 동일성 유지 ETKDG 재시도에서 2개 회수, 6개 미복구. ADMET-AI 1,751개 전체에 예측 완료, 누락 0개.
- GNINA는 1,745개 구조에서 각각 3개 자세(총 5,235개)를 점수화했다. 나머지 6개는 3D 구조를 복구하지 못해 도킹 점수가 없다. ADMET 예측은 1,751개 모두 완료됐다.
- QSAR와 GNINA 점수를 각각 높이는 파레토 집합은 12개였고, Murcko 골격 중복을 줄인 검토용 목록은 11개다. 검토 목록은 단일 통합 점수로 선정하지 않았다. 0.8 이상인 ADMET 분류 점수는 경고 검토 표식일 뿐 안전성 판정이 아니다.
- 통합 결과와 방법별 개수는 `output/dpp4_reinvent_integrated_summary.json`, 전체 결과는 `output/dpp4_reinvent_integrated_results.csv.gz`, 파레토 검토 목록은 `output/dpp4_reinvent_pareto_review_20.csv`에 기록했다.

## 재현 파일

- 설정과 시드: `input/sampling_de_novo.toml`, `input/sampling_mol2mol.toml`, `input/dpp4_seed_molecules.smi`, `input/mol2mol_seed_molecules.smi`
- raw 생성 출력과 로그: `output/reinvent_pubchem_raw.csv`, `output/mol2mol_raw.csv`, `output/*.log`
- 생성물 분석 재현 코드: `analyze_reinvent_generation.py`
- 생성물 전체 구조/속성/QSAR: `output/dpp4_reinvent_generated_scored.csv`
- 동일 약물유사성 기준 통과, 비동일 구조 큐: `output/dpp4_reinvent_screening_queue.csv.gz`
- 처리량과 중복/통과 요약: `output/dpp4_reinvent_generation_summary.json`
- 생성 QSAR 분포·유사도 그림과 상위 예시 구조: `output/figures/dpp4_reinvent_qsar_distribution.png`, `output/figures/dpp4_reinvent_top12_structures.png`
- QSAR와 GNINA의 독립 점수 비교 및 파레토 구조: `output/figures/dpp4_reinvent_qsar_gnina_landscape.png`, `output/figures/dpp4_reinvent_pareto_structures.png`
- 통합 재현: `integrate_reinvent_results.py`; 그림 재생성: `make_reinvent_figures.py`
- RDKit 3D 준비: 기존 `experiment/03_screening_library/prepare_dpp4_gnina_queue.py`의 추가 queue/output 경로 옵션을 사용한다.
- 3D 재시도: `retry_reinvent_3d.py`
- GNINA 실행/요약: `experiment/03_screening_library/run_dpp4_gnina_queue.py`, `summarize_dpp4_gnina_queue.py`의 `--run-dir` 옵션.
- ADMET-AI: `experiment/03_screening_library/run_dpp4_admet_screen.py`에 입력·출력 경로를 전달한다.

중간 SDF 청크와 ADMET chunk cache는 `.gitignore` 처리한다. 최종 압축 통합표, 요약 JSON, 그림과 재현 스크립트는 보존한다.
