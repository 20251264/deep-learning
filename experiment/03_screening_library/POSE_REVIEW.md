# DPP-4 후보 도킹 포즈 및 ChEMBL 활성 기록 검토

## 방법

- GNINA v1.3.3에서 후보별 생성된 3개 자세 중 CNN_VS가 가장 높은 포즈 1개를 선택했습니다. 점수가 높은 포즈를 사후에 선택한 것이므로, 다음 독립 검증 없이 실제 결합을 증명하지 않습니다.
- 수용체는 사람 DPP-4의 2IIT X-ray 구조(2.35 Å)에서 제거한 연구 리가드 위치를 기준으로 도킹했습니다. 선택한 포즈에서 리가드와 수용체 헤비 원자 사이 최소 거리를 잔기단위로 계산했습니다.
- 열의 `N/O/S <3.5 Å`는 인접한 극성 원자 쌍의 개수입니다. 수소 위치와 결합 각도를 검사하지 않았으므로 수소결합으로 확정하지 않았습니다.
- ChEMBL REST API에서 사람 DPP-4 타겟 ID `CHEMBL284`에 대한 활성 기록을 물질별로 조회했습니다. 조회 시점에 사용한 데이터베이스는 ChEMBL 37입니다.

## 결과

| ChEMBL ID | 선택 포즈 CNN_VS | Glu205 거리 (Å) | Glu206 거리 (Å) | Ser630 거리 (Å) | 극성 원자쌍 (<3.5 Å) | 사람 DPP-4 활성 기록 수 |
|---|---:|---:|---:|---:|---:|---:|
| CHEMBL1182350 | 8.39 | 2.85 | 2.80 | 3.38 | 4 | 0 |
| CHEMBL1197125 | 8.26 | 2.75 | 2.89 | 3.33 | 4 | 0 |
| CHEMBL1185114 | 8.21 | 2.80 | 2.70 | 3.31 | 4 | 0 |
| CHEMBL1739111 | 8.17 | 2.77 | 2.85 | 2.93 | 7 | 0 |
| CHEMBL1739445 | 8.16 | 3.15 | 2.83 | 3.51 | 5 | 0 |
| CHEMBL1649911 | 8.10 | 2.93 | 3.31 | 3.22 | 3 | 0 |
| CHEMBL4781268 | 7.63 | 3.15 | 3.91 | 3.70 | 6 | 0 |
| CHEMBL482420 | 6.71 | 3.19 | 3.40 | 3.53 | 3 | 0 |
| CHEMBL5013572 | 6.58 | 2.83 | 2.89 | 2.95 | 11 | 0 |
| CHEMBL611367 | 6.57 | 3.21 | 3.43 | 3.39 | 0 | 0 |

- 10개 모두 기존 DPP-4 억제제의 결합 위치와 관련된 Glu205/Glu206 근방에 포즈가 자리했습니다. 열 후보에서 조회된 인간 DPP-4 활성 기록은 전혀 없었습니다. 따라서 이런 포즈와 점수는 추가 실험을 검토할 수있는 가설을 제시할 뿐, 기존 활성이나 실제 억제를 뜻하지 않습니다.
- 극성 인접 원자쌍 수가 0개인 CHEMBL611367에도 Glu205/206 주변 포즈와 CNN_VS 값이 나왔으므로 GNINA 점수만으로 상호작용을 판정할 수 없음을 보여줍니다.
- `dpp4_shortlist_best_poses.sdf`에 선정한 10개 포즈를 보존했고, `dpp4_shortlist_residue_contacts.csv`에는 자세한 잔기별 거리를 저장했습니다. 접촉 히트맵은 `figures/dpp4_shortlist_pose_contact_heatmap.png`입니다.
- 실재 활성 자료가 없다는 결과는 ChEMBL에 등록된 기록의 부재를 뜻합니다. 미측정 또는 미등록을 비활성으로 해석하지 않습니다.

## 저장 파일

- 재현 코드: `experiment/03_screening_library/analyze_dpp4_shortlist_poses.py`
- 포즈 요약: `output/dpp4_shortlist_pose_review.csv`
- 잔기 접촉 표: `output/dpp4_shortlist_residue_contacts.csv`
- ChEMBL 활성 검색 결과: `output/dpp4_shortlist_chembl_activity_crosscheck.csv`
- ChEMBL API 상태/버전: `output/dpp4_shortlist_chembl_api_status.json`
- ChEMBL 리가드 ID로 조회하는 생성 포즈: `output/dpp4_shortlist_best_poses.sdf`

## 참고 자료

- [RCSB PDB 2IIT](https://www.rcsb.org/structure/2IIT): 인간 DPP-4 와 선형 해상도 2.35 Å의 X-ray 구조.
- [RCSB PDB-101 DPP-4 inhibitor](https://pdb101.rcsb.org/global-health/diabetes-mellitus/drugs/dpp4-inhibitor/target/dpp4): 기존 DPP-4 억제제의 Glu205/Glu206 상호작용 및 S1 포켓 점유 설명.
- ChEMBL REST: https://www.ebi.ac.uk/chembl/api/data/activity.json?molecule_chembl_id=CHEMBL1182350&target_chembl_id=CHEMBL284 ; API version and retrieval time are recorded in the JSON file listed above.
