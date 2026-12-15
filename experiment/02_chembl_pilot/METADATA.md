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

## 수용체 입력과 탐색 상자 경고 점검 (2026-12-15)

### 경고가 발생하는 위치

GNINA 소스 코드를 확인한 결과 `initial pose not within box`는 도킹 입력 SDF를 읽는 순간의 시작 좌표 경고가 아닙니다. 탐색으로 생성된 자세를 정제하기 시작할 때 해당 자세가 상자 안에 있는지 확인하며 출력됩니다. 상자 밖이면 GNINA가 경계 제약을 강화해 최대 5회 더 정제하며, 반복 후에도 상자 밖인 경우 점수를 최댓값으로 설정합니다([해당 GNINA 소스](https://github.com/gnina/gnina/blob/6fe1ce2/gninasrc/main/main.cpp)).

### 상자 여유값 비교 결과

- 기존 실행은 GNINA 기본값과 같은 `--autobox_add 4`를 사용했습니다. 24개 화합물에서 정제 시작 경고 26회가 발생했고, 상자 밖 재시도 메시지 10회가 `CHEMBL590557`에서 나왔습니다.
- 기준 리간드 중심에 입력 분자 좌표를 평행이동한 별도 진단에서는 24개 중 23개의 중원자가 추정 상자 안에 놓였지만, 정제 시작 경고 4회와 상자 밖 재시도 메시지 27회가 발생했습니다. 경고가 발생하는 단계가 입력 좌표 읽기가 아닌 정제 단계임을 확인했으므로, 이 평행이동은 해결책으로 채택하지 않습니다. 진단 스크립트와 결과는 비교 기록으로 보관합니다.
- `--autobox_add 8` 비교 실행에서는 24개 모두 결과를 얻어 총 216개 자세가 저장됐습니다. 정제 시작 경고는 24회 남았지만 상자 밖 재시도 메시지는 `CHEMBL6134099`에서 2회로 감소했습니다. 기본 설정에서 보인 10회의 재시도 메시지보다 적었습니다.
- 기준 리간드도 `--autobox_add 8`로 재도킹했습니다. 9개 자세가 생성됐고 최고 순위 RMSD는 `0.894920 Å`, CNNscore는 `0.9706195593`이었습니다. 기본값의 RMSD `0.915765 Å`, CNNscore `0.9691745639`보다 나빠지지 않았습니다.
- 후속 파일럿에서 `--autobox_add 8`을 시험 설정으로 사용하되, 처리 시간과 더 다양한 분자 크기에서의 동작을 확인한 뒤 대규모 계산 설정을 확정합니다. 이 값을 전체 라이브러리에 대한 최종 설정으로 확정한 것은 아닙니다.

### 수용체 경고 비교

수용체 원본 PDB를 Open Babel `3.2.1`로 수소를 추가한 고정 수용체 PDBQT로 변환(`-xr -h`)할 때에도 방향족 결합 해석 경고가 발생했습니다. 생성된 PDBQT를 GNINA에 입력했을 때 GNINA 로그에는 해당 경고가 없었습니다. 기준 리간드 재도킹은 PDBQT 입력에서도 9개 자세, CNNscore `0.9691745639`, RMSD `0.915765 Å`로 원래 PDB 입력 결과와 같았습니다. 다만 변환 단계의 경고는 여전히 남았고 단일 리간드만 비교했으므로, PDBQT를 주 수용체로 채택하거나 경고가 무해하다고 결론내리지는 않습니다. 수용체의 양성자화·전하 및 대규모 순위 성능은 여전히 추가 확인 대상입니다.

### 재현 명령과 산출물

기본 파일럿 입력을 유지하고 상자 여유값만 8 Å로 바꾼 명령:

```text
gnina -r /work/experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb \
  -l /work/experiment/02_chembl_pilot/input/dpp4_positive_control_pilot_24.sdf \
  --autobox_ligand /work/experiment/01_structure_validation/input/2iit_872_reference.sdf \
  --autobox_add 8 --seed 20261214 --device 0 --cpu 4 --cnn_scoring rescore \
  --out /work/experiment/02_chembl_pilot/output/dpp4_positive_control_pilot_24_autobox_add8_docked.sdf \
  --log /work/experiment/02_chembl_pilot/output/gnina_autobox_add8_diagnostic.log
```

- 평행이동 입력 시험: `center_pilot_conformers.py`, `input/dpp4_positive_control_pilot_24_centered.sdf`, `output/coordinate_box_diagnostics.json`, `output/dpp4_positive_control_pilot_24_centered_docked.sdf`, `output/gnina_centered_diagnostic.log`, `output/gnina_centered_console.log`.
- 여유값 8 Å 파일럿: `output/dpp4_positive_control_pilot_24_autobox_add8_docked.sdf`, `output/gnina_autobox_add8_diagnostic.log`, `output/gnina_autobox_add8_console.log`.
- 두 상자 설정과 기준 리간드 비교를 정리한 기계 판독 요약: `../01_structure_validation/output/protocol_diagnostic_summary.json`. 생성 스크립트: `../01_structure_validation/summarize_protocol_diagnostics.py`.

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
