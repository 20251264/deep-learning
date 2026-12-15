# 2IIT A 체인 기준 리간드 재도킹 점검

## 목적

선정한 수용체 준비 방법, 기준 리간드, GNINA 실행 환경과 결합 부위 탐색 상자를 이용해 리간드 872의 결정 구조상 결합 자세를 재현할 수 있는지 확인했습니다. 이 계산은 단일 단백질-리간드 구조에 대한 절차 점검입니다. 약효를 증명하거나 GNINA의 후보 순위 성능을 폭넓게 검증한 것은 아닙니다.

## 입력 자료와 출처

- 단백질 구조: `../structures/2IIT.pdb` (출처: https://files.rcsb.org/download/2IIT.pdb)
- 기준 리간드: 같은 PDB 구조에서 추출한 구성 성분 872, A 체인, 잔기 번호 9001.
- 화학 결합 연결과 입체화학: RCSB 화학 구성 요소 사전(CCD) 파일 `input/872_ccd.cif` (출처: https://files.rcsb.org/ligands/download/872.cif)
- 수용체 입력: `input/2iit_chainA_receptor_raw.pdb` (A 체인의 단백질 `ATOM` 기록만 포함. 수소 원자를 추가하지 않았고 다른 체인 및 `HETATM` 기록은 제외.)
- 기준 리간드 입력: `input/2iit_872_reference.sdf`. 중원자 좌표는 공결정 PDB 구조에서 가져왔으며, 원자 이름·결합 차수·방향족성·입체화학은 CCD 정보와 일치시켰습니다.
- CCD의 이상 좌표 파일도 확인했지만 결정 구조 좌표를 대체하는 데 사용하지 않았습니다. 처음에 시도한 Open Babel PDB-SDF 변환은 방향족 결합 해석 경고를 출력해 제외했으며, 파일은 `output/failed_obabel_aromatic_bond_inference/`에 보관했습니다.

## 프로그램과 실행 환경

- GNINA: `v1.3.3`, 커밋 `6fe1ce2`, Docker 이미지 `gnina/gnina:v1.3.3`
- GNINA 배포 및 사용 안내: https://github.com/gnina/gnina/releases/tag/v1.3.3 및 https://github.com/gnina/gnina
- 공식 Docker 이미지 목록: https://hub.docker.com/r/gnina/gnina/tags
- Open Babel: `3.2.1` (처음 시도한 PDB-SDF 변환에만 사용)
- RDKit: 호스트 Python 환경에 설치 (SDF 생성·분석 및 RMSD 계산에 사용)
- 호스트 환경: Windows 11 및 Ubuntu WSL2, Docker GPU 연결 사용
- GPU: NVIDIA GeForce RTX 4060 (`nvidia-smi`에서 8188 MiB 보고)
- GNINA 컨테이너에서 CUDA 12.6 확인. 호스트의 PyTorch는 CPU 전용이며 GNINA 계산에는 사용하지 않았습니다.
- Docker 이미지 다이제스트: `gnina/gnina@sha256:9da3dc61eef272cecb60798933a9a977d028c47024845fdf1f05a941ce5e25a2`
- CPU: Intel Core i7-14700, 호스트에서 물리 코어 20개 / 논리 프로세서 28개 확인
- 시스템 메모리는 당시 확인하지 않았으므로 추정하지 않습니다.

## 구조 준비 스크립트

저장소 최상위 폴더에서 실행합니다.

```powershell
python experiment/01_structure_validation/prepare_2iit.py
python experiment/01_structure_validation/build_872_reference_sdf.py
```

추출 스크립트는 A 체인의 단백질 원자와 리간드 872/9001을 선택합니다. SDF 생성 스크립트는 CCD에서 화학 구조 정의를 가져오고 PDB 리간드에서 관측된 중원자 좌표를 사용합니다. 실험 pH에 따른 양성자화 상태는 지정하지 않았습니다.

## GNINA 실행 명령

컨테이너의 기본 실행 프로그램 대신 GNINA 실행 파일을 직접 호출했습니다.

```powershell
docker run --rm --gpus all --mount "type=bind,source=<REPOSITORY_ROOT>,target=/work" -w /work `
  --entrypoint /usr/local/bin/gnina gnina/gnina:v1.3.3 `
  -r /work/experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb `
  -l /work/experiment/01_structure_validation/input/2iit_872_reference.sdf `
  --autobox_ligand /work/experiment/01_structure_validation/input/2iit_872_reference.sdf `
  --seed 20261214 --device 0 --cnn_scoring rescore `
  --out /work/experiment/01_structure_validation/output/2iit_872_redocked.sdf `
  --log /work/experiment/01_structure_validation/output/2iit_872_redocking.log
```

GNINA는 9개 자세를 생성했습니다. 컨테이너에서 CUDA 12.6을 확인했고 RTX 4060을 `--device 0`으로 지정했습니다. 실행 중 Open Babel의 방향족 결합 해석 경고가 발생했습니다. 후속 확인 결과, 이 경고는 수용체 PDB에서 결합 차수를 추정하는 과정과 관련됐습니다. CCD 기준 리간드 SDF만 별도 변환했을 때는 같은 경고가 없었습니다. 경고가 있었지만 GNINA 계산은 완료됐습니다. 대규모 스크리닝 전에 수용체 결합 차수 처리를 검토해야 합니다.

## 결과

- 생성된 자세: 9개
- 가장 높은 순위 자세: CNNscore `0.9691745639`, CNNaffinity `8.0287923813`, minimizedAffinity `-8.77671 kcal/mol`
- 최고 순위 자세의 대칭성을 고려한 직접 중원자 RMSD: `0.915765 Å`
- RMSD 계산: 기준 리간드와 도킹 리간드의 그래프 구조가 같은 원자 대응을 비교해 최소값을 구했습니다. 회전·이동 정렬은 적용하지 않았으며, 기준 좌표는 공결정 구조의 A 체인 리간드 872입니다.
- 자세별 결과: `output/redocking_pose_metrics.csv`
- 전체 도킹 결과: `output/2iit_872_redocked.sdf`
- GNINA 로그: `output/2iit_872_redocking.log`

이 단일 리간드에서 결정 구조와 가까운 자세를 얻은 결과는 소규모 파일럿을 진행할 근거가 됩니다. 그러나 가상 스크리닝에서 활성 물질을 잘 찾아내는지, 점수가 실험 결합력을 반영하는지, ADMET를 예측할 수 있는지, 다른 화학 구조에서도 성능이 유지되는지를 입증하지는 않습니다. CNNscore와 CNNaffinity는 모델 점수이며 실험으로 측정한 결합력은 아닙니다.

## 이 단계에서 얻은 점과 다음 단계에 미치는 영향

- GNINA가 선택한 수용체와 결합 부위 설정에서 기준 리간드의 결정 구조와 가까운 자세를 만들 수 있음을 확인했습니다. 이 결과를 바탕으로 동일한 준비 절차를 소규모 여러 화합물 파일럿에 적용할 수 있었습니다.
- 수용체 PDB를 읽을 때 방향족 결합 해석 경고가 발생한다는 점도 확인했습니다. 경고가 있어도 계산은 끝났지만, 대규모 스크리닝 결과를 해석하기 전에 수용체 결합차수 처리를 검토해야 합니다.
- 단일 기준 리간드의 재도킹만으로는 여러 화합물의 일괄 입력·저장이나 후보 순위 성능을 알 수 없습니다. 따라서 이 단계는 계산 절차의 초기 확인에 해당하며, 이후 양성 대조군 파일럿과 별도의 후보 스크리닝이 필요합니다.

## 한계와 후속 확인 사항

- 수용체에는 A 체인의 `ATOM` 기록만 남겼습니다. 물, 당사슬, 나트륨, B 체인과 공결정 리간드는 수용체에서 제외했습니다.
- pH에 따른 양성자화 상태나 물 분자가 매개하는 상호작용은 분석하지 않았습니다.
- Open Babel 경고는 후속 확인에서 수용체 PDB 해석과 연결됐습니다. 규모를 키우기 전에 수용체 결합 차수 처리를 확인해야 합니다.
- 이번 단계에서는 ChEMBL 화합물 규모나 후속 필터를 정하지 않았습니다.
- 대규모 실행 전 여러 자세를 확인하고 GNINA의 GPU·실행 환경 및 수용체 처리를 검토한 뒤, 기록을 남기는 소규모 파일럿으로 처리량을 측정해야 합니다.

## 경고 검토와 대체 수용체 입력 비교 (2026-12-15)

### 수용체 방향족 결합 해석 경고

- 원래의 단백질 PDB 입력은 GNINA 실행 중 Open Babel의 `Failed to kekulize aromatic bonds` 경고를 냈습니다. GNINA 공식 소스에서 입력 PDB를 읽는 과정에 Open Babel이 사용됨을 확인했습니다. 경고에 해당하는 특정 잔기나 원자는 이 점검에서 식별하지 못했습니다.
- 진단 목적으로 Open Babel `3.2.1`에서 원래 수용체를 수소를 추가한 고정 수용체 PDBQT로 변환했습니다(`-xr -h`). PDB에서 PDBQT로 변환하는 단계에서는 같은 경고가 발생했지만, GNINA가 생성된 PDBQT를 읽고 기준 리간드를 도킹할 때는 경고가 다시 나오지 않았습니다.
- PDBQT 대체 입력에서도 9개 자세가 생성됐고, 최고 순위 CNNscore는 `0.9691745639`, 중원자 RMSD는 `0.915765 Å`로 원래 PDB 입력 결과와 같았습니다. PDBQT 생성 과정의 경고가 남아 있고 비교 대상도 기준 리간드 하나뿐이므로, 이 결과만으로 경고가 무해하다거나 대체 수용체가 전반적으로 더 정확하다고 결론내리지는 않습니다. 주 스크리닝 입력은 비교 가능성을 위해 원래 PDB로 유지합니다.
- 변환 결과와 로그: `output/diagnostic_receptor_obabel.pdbqt`, `output/obabel_receptor_diagnostic.log`, `output/gnina_obabel_pdbqt_diagnostic.log`, `output/gnina_obabel_pdbqt_diagnostic_console.log`.

재현 명령:

```text
obabel -ipdb /work/experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb \
  -opdbqt -O /work/experiment/01_structure_validation/output/diagnostic_receptor_obabel.pdbqt -xr -h
gnina -r /work/experiment/01_structure_validation/output/diagnostic_receptor_obabel.pdbqt \
  -l /work/experiment/01_structure_validation/input/2iit_872_reference.sdf \
  --autobox_ligand /work/experiment/01_structure_validation/input/2iit_872_reference.sdf \
  --seed 20261214 --device 0 --cpu 4 --cnn_scoring rescore \
  --out /work/experiment/01_structure_validation/output/2iit_872_redocked_obabel_pdbqt_diagnostic.sdf \
  --log /work/experiment/01_structure_validation/output/gnina_obabel_pdbqt_diagnostic.log
```

### 탐색 상자 경고와 여유값 비교

GNINA 소스에서 `initial pose not within box`는 입력 SDF를 처음 읽을 때가 아니라, 탐색으로 얻은 자세를 정제하기 시작할 때 상자 안에 있는지 확인하며 출력되는 것을 확인했습니다. GNINA는 상자 밖이면 경계 제약을 강화해 최대 5회 정제를 시도하고, 끝까지 상자 밖인 경우 점수를 최댓값으로 설정합니다([GNINA 소스](https://github.com/gnina/gnina/blob/6fe1ce2/gninasrc/main/main.cpp)).

- 기존 기본 여유값 `--autobox_add 4` 파일럿: 24개 화합물에서 26회의 정제 시작 경고가 나왔습니다. 그중 `CHEMBL590557`에서 상자 밖 재시도 메시지 10회가 기록됐습니다.
- 비교 실행 `--autobox_add 8`: 24개 입력 모두에서 총 216개 자세가 생성됐습니다. 정제 시작 경고 24회는 남았지만, 상자 밖 재시도 메시지는 `CHEMBL6134099`에서 2회로 줄었습니다. 재시도 후 최종 실패를 뜻하는 추가 메시지는 없었습니다.
- 기준 리간드 재도킹도 여유값 8 Å로 실행했습니다. 9개 자세가 생성됐고 최고 순위 중원자 RMSD는 `0.894920 Å`, CNNscore는 `0.9706195593`이었습니다. 기본 여유값 결과(RMSD `0.915765 Å`, CNNscore `0.9691745639`)보다 나빠지지 않았습니다.
- 따라서 다음 파일럿에서는 `--autobox_add 8`을 시험 설정으로 사용하고, 처리 시간과 더 다양한 분자 크기에서 상자 내 자세가 유지되는지 확인합니다. 아직 모든 ChEMBL 화합물에 대한 최종 설정으로 확정한 것은 아닙니다.
- 비교 실행 결과: `output/2iit_872_redocked_autobox_add8_diagnostic.sdf`, `output/gnina_redock_autobox_add8_diagnostic.log`, `output/gnina_redock_autobox_add8_diagnostic_console.log`.
