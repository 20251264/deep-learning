# DPP-4 ChEMBL 양성 대조군 및 처리 시간 파일럿

## 목적과 결과 해석

### 왜 파일럿을 했나

기준 리간드 한 개의 재도킹만으로는 여러 구조를 한꺼번에 넣었을 때 입력 파일이 처리되는지, 각 화합물의 결과가 빠짐없이 기록되는지, GPU를 사용하는 도킹 실행 시간이 어느 정도인지 알 수 없습니다. 그래서 대규모 스크리닝에 앞서 소수의 화합물로 일괄 입력·출력과 계산 실행을 점검했습니다. 이 파일럿은 프로젝트의 최종 후보를 찾기 위해 반드시 거쳐야 하는 단계는 아니지만, 큰 계산을 시작하기 전에 실행 절차와 잠재적인 오류를 확인하려고 선택한 사전 점검입니다.

### 무엇을 확인했나

24개 모두 입력되고 각 화합물의 도킹 결과 9개씩, 총 216개 자세가 저장됐습니다. 실행은 종료 코드 0으로 완료됐고 Docker 시작을 포함해 약 158초가 걸렸습니다. 동시에 수용체 PDB의 Open Babel 방향족 결합 해석 경고와 초기 자세가 탐색 상자 밖에 있다는 경고 26회를 확인했습니다. 따라서 파일럿으로 일괄 실행과 저장이 작동하고 대략적인 소규모 처리 시간을 기록할 수 있었으며, 대규모 실행 전에 수용체·탐색 상자 경고를 검토해야 한다는 점도 확인했습니다.

사용한 24개 화합물은 ChEMBL에 실험 활성이 보고된 DPP-4 활성 물질입니다. 계산 절차를 점검하는 **양성 대조군**이지 새로 찾은 후보가 아닙니다. 또한 무작위 ChEMBL 표본이 아니므로 전체 화학물질 목록을 대표하지 않고, 활성 물질과 비활성 물질을 GNINA가 구분할 수 있는지 검증한 결과도 아닙니다. 대규모 스크리닝의 데이터 규모, 점수 기준, 후보 물질은 아직 정하지 않았습니다.

## 데이터와 구조 준비

- 자료 출처: ChEMBL Web Services. 사람 DPP4 표적 `CHEMBL284`, ChEMBL 37 (배포일 2026-05-01).
- 조회 조건: IC50, 단위 nM, pChEMBL 7 이상, `potential_duplicate=0`. 구조 준비 단계에서 측정 관계가 정확히 `=`, 표준 측정값, 유효성 관련 설명 없음, 사람 표적, 해석 가능한 입체화학 SMILES 조건을 추가로 적용했습니다.
- 페이지 단위 조회에서 활성 측정 기록 2,511건을 받았습니다. 구조 정규화와 중복 제거를 하고 붕소 포함 구조, 니트릴, 알데하이드, 아실 할라이드, 에폭사이드, α,β-불포화 카보닐 구조를 제외한 뒤 서로 다른 구조 1,549개가 남았습니다.
- Morgan 반경 2, 2,048비트 지문을 이용한 MaxMin 다양성 선택으로 24개를 결정적으로 골랐습니다(난수 시드 `20261214`). RDKit ETKDG로 3차원 구조를 만들 때 같은 시드와 각 구조의 순번을 사용했고, 가능한 경우 MMFF로 구조를 최적화했습니다.
- 반응성이 있거나 공유결합을 형성할 수 있는 흔한 작용기를 제외한 것은 이번 비공유결합 파일럿에 적용한 프로젝트 규칙입니다. 모든 DPP-4 연구에 일반적으로 적용되는 화학 규칙은 아닙니다.

## 사용 프로그램과 실행 조건

- GNINA `v1.3.3`, Docker 이미지 `gnina/gnina:v1.3.3`; GPU 장치 `--device 0`, GPU 사용 `--gpus all`, CPU 4개, `--cnn_scoring rescore`, 난수 시드 `20261214`.
- 수용체: `../01_structure_validation/input/2iit_chainA_receptor_raw.pdb`. 탐색 상자는 공결정 리간드 872의 위치를 기준으로 `--autobox_ligand` 옵션을 사용해 정했습니다(`../01_structure_validation/input/2iit_872_reference.sdf`).
- 실행 스크립트 순서: `fetch_chembl_activities.py`, `prepare_pilot.py`, GNINA 계산, `summarize_pilot.py`.
- 컨테이너에서 `/work` 경로로 저장소를 연결해 실행한 GNINA 명령:

```text
gnina -r /work/experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb \
  -l /work/experiment/02_chembl_pilot/input/dpp4_positive_control_pilot_24.sdf \
  --autobox_ligand /work/experiment/01_structure_validation/input/2iit_872_reference.sdf \
  --seed 20261214 --device 0 --cpu 4 --cnn_scoring rescore \
  --out /work/experiment/02_chembl_pilot/output/dpp4_positive_control_pilot_24_docked.sdf \
  --log /work/experiment/02_chembl_pilot/output/gnina_pilot.log
```

## 결과

- 종료 코드 0. 입력 화합물 24개 모두 결과를 얻었고, 화합물마다 자세 9개씩 총 216개 자세가 저장됐습니다. 입력 누락이나 예상하지 못한 추가 화합물은 없습니다.
- 화합물마다 CNNscore가 가장 높은 자세의 점수를 `output/pilot_docking_metrics.csv`에 정리했습니다. 이는 모델 예측값이지 실험으로 측정한 약효가 아닙니다. 절차 확인용 자료이며 후보 목록으로 해석하면 안 됩니다.
- Docker 시작을 포함한 실행 시간은 158.093초였습니다(이 소규모 실행에서 화합물당 평균 약 6.6초). 이 속도를 2,921,148개에 단순 적용하면 순차 계산 약 223일이라는 산술값이 나옵니다. 양성 대조군 24개만 사용했고, 라이브러리 내려받기와 구조 준비, 실패 처리, 병렬 실행, 분자 크기 차이를 반영하지 않았으므로 실제 예상 시간은 아닙니다.
- `initial pose not within box` 경고가 서로 다른 24개 화합물에 대해 총 26회 출력됐습니다. 그래도 GNINA는 화합물마다 9개 자세를 반환했습니다. 상위 자세의 중심이 기준 리간드 중심에서 10 Å 이내였다는 점은 대략적인 위치 확인일 뿐, 도킹 자세의 정확도나 점수 순위를 검증한 것은 아닙니다.
- GNINA가 수용체 PDB를 읽을 때 Open Babel의 방향족 결합 해석(kekulization) 경고가 발생했습니다. CCD 기준 리간드 SDF를 별도로 변환했을 때는 같은 경고가 나오지 않았습니다. GNINA 계산은 경고 후에도 완료됐지만, 대규모 계산 전에 수용체의 결합차수 처리를 검토해야 합니다.

## 재현 방법

저장소 최상위 폴더에서 Docker/GNINA의 GPU 사용과 Python RDKit을 준비한 뒤 다음 스크립트를 실행합니다.

```powershell
python experiment/02_chembl_pilot/fetch_chembl_activities.py
python experiment/02_chembl_pilot/prepare_pilot.py
# 위 GNINA 명령을 실행한 다음 요약 파일을 생성합니다.
python experiment/02_chembl_pilot/summarize_pilot.py
```

ChEMBL 조회는 실행 시점에 따라 달라질 수 있습니다. 이번 계산에 사용한 자료는 저장된 원본 응답과 목록 파일에 보존했습니다.

## 파일 안내

- 조회한 활성 측정 자료: `input/chembl_dpp4_ic50_pchembl_ge7.json`
- 파일럿 구조 및 연결 정보: `input/dpp4_positive_control_pilot_24.sdf`, `.csv`, `input/pilot_manifest.json`
- GNINA 자세와 로그: `output/dpp4_positive_control_pilot_24_docked.sdf`, `output/gnina_console.log`, `output/gnina_pilot.log`
- 요약 자료: `output/pilot_docking_metrics.csv`, `output/pilot_runtime_summary.json`
