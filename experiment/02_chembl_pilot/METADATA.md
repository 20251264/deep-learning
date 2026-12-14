# DPP-4 ChEMBL positive-control and runtime pilot

## Purpose and interpretation

This bounded run checks ChEMBL activity-data handling, ligand preparation, GNINA execution, output capture, and approximate runtime. Its 24 molecules are known DPP-4 actives selected from experimental ChEMBL records. They are positive controls, not novel hits, a random ChEMBL sample, or evidence that GNINA can rank actives against inactives. No final virtual-screening library size, scoring cutoff, or candidate has been selected.

## Data and preparation

- Source: ChEMBL Web Services, human DPP4 target `CHEMBL284`, ChEMBL 37 (release date 2026-05-01).
- Query: IC50, nM, pChEMBL >= 7, `potential_duplicate=0`; the preparation step further requires exact relation `=`, standard flag, no validity comment, human target, and parseable isomeric SMILES.
- The paged query returned 2,511 activity rows. After structure normalization/deduplication and excluding boron compounds, nitriles, aldehydes, acyl halides, epoxides, and alpha,beta-unsaturated carbonyls, 1,549 unique structures were eligible.
- 24 were selected deterministically by MaxMin diversity on Morgan radius 2, 2048-bit fingerprints (seed 20261214). RDKit ETKDG generated conformers with the same seed plus record index; MMFF optimization was applied when parameters were available.
- The exclusions avoid common covalent/reactive motifs for this non-covalent pilot; they are a project-specific preparation rule, not a universal DPP-4 chemistry rule.

## Software and run

- GNINA `v1.3.3`, Docker image `gnina/gnina:v1.3.3`; GPU `--device 0`, `--gpus all`, `--cpu 4`, `--cnn_scoring rescore`, seed `20261214`.
- Receptor: `../01_structure_validation/input/2iit_chainA_receptor_raw.pdb`; search box centered from crystallographic ligand 872 in `../01_structure_validation/input/2iit_872_reference.sdf` via `--autobox_ligand`.
- Script: `fetch_chembl_activities.py`, then `prepare_pilot.py`; summarize outputs with `summarize_pilot.py`.
- GNINA invocation (container mounted at `/work`):

```text
gnina -r /work/experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb \
  -l /work/experiment/02_chembl_pilot/input/dpp4_positive_control_pilot_24.sdf \
  --autobox_ligand /work/experiment/01_structure_validation/input/2iit_872_reference.sdf \
  --seed 20261214 --device 0 --cpu 4 --cnn_scoring rescore \
  --out /work/experiment/02_chembl_pilot/output/dpp4_positive_control_pilot_24_docked.sdf \
  --log /work/experiment/02_chembl_pilot/output/gnina_pilot.log
```

## Results

- Exit code 0; 24/24 molecules returned, 9 poses each (216 poses total); no missing or extra output IDs.
- Per molecule, the pose with highest CNNscore is summarized in `output/pilot_docking_metrics.csv`. These scores are model outputs, not experimental potency measurements. The table is for pipeline inspection only; do not treat it as a hit list.
- Wall time including Docker startup: 158.093 s (about 6.6 s/input molecule in this small run). A purely arithmetic sequential extrapolation to 2,921,148 compounds is about 223 days. This is not a runtime forecast: the selected active set is biased, and the arithmetic omits library download/preparation, failures, parallel execution, and molecule-size variation.
- 26 `initial pose not within box` messages appeared, associated with 24 unique IDs. GNINA still returned nine poses for every molecule. The output top-pose centroids were within 10 Å of the reference-ligand centroid, a coarse sanity check only; neither observation validates pose accuracy or score ranking.
- The non-fatal Open Babel aromatic-bond kekulization warning is triggered when parsing the receptor PDB. A separate direct conversion check did not produce it for the CCD-based reference-ligand SDF. GNINA completed despite the warning. Receptor bond-order handling should be reviewed before scaling up.

## Reproduction

Run from the repository root after Docker/GNINA GPU access and Python RDKit are available:

```powershell
python experiment/02_chembl_pilot/fetch_chembl_activities.py
python experiment/02_chembl_pilot/prepare_pilot.py
# Run the GNINA command above, then:
python experiment/02_chembl_pilot/summarize_pilot.py
```

The query is live; the saved raw response and manifest preserve the data snapshot used here. Future ChEMBL responses may differ.

## Files

- Input activity response: `input/chembl_dpp4_ic50_pchembl_ge7.json`
- Pilot structures and mapping: `input/dpp4_positive_control_pilot_24.sdf`, `.csv`, `input/pilot_manifest.json`
- GNINA poses/logs: `output/dpp4_positive_control_pilot_24_docked.sdf`, `output/gnina_console.log`, `output/gnina_pilot.log`
- Summary data: `output/pilot_docking_metrics.csv`, `output/pilot_runtime_summary.json`
