# 2IIT Chain A reference-ligand redocking check

## Purpose

Check that the selected receptor preparation, reference ligand, GNINA container,
and binding-site box can reproduce the crystallographic pose of ligand 872.
This is a single-complex protocol check, not evidence of drug efficacy and not
a broad validation of GNINA ranking performance.

## Inputs and provenance

- Protein structure: `../structures/2IIT.pdb`, downloaded from
  https://files.rcsb.org/download/2IIT.pdb
- Reference ligand instance: component 872, Chain A, residue 9001, extracted
  from the same PDB structure.
- Chemical connectivity and stereochemistry: RCSB Chemical Component Dictionary
  file `input/872_ccd.cif`, from https://files.rcsb.org/ligands/download/872.cif
- Selected receptor input: `input/2iit_chainA_receptor_raw.pdb` (Chain A `ATOM`
  records; no added hydrogens; other chains and `HETATM` records omitted).
- Reference ligand input: `input/2iit_872_reference.sdf`. Heavy-atom coordinates
  are from the co-crystal PDB instance; atom names, bond orders, aromaticity,
  and stereochemistry are matched to the CCD.
- Original CCD ideal-coordinate download was inspected but not used for the
  crystal-pose coordinates. The initial Open Babel PDB-to-SDF attempt is kept
  under `output/failed_obabel_aromatic_bond_inference/` and excluded because it
  emitted an aromatic-bond kekulization warning.

## Software and execution environment

- GNINA: `v1.3.3`, commit `6fe1ce2`, Docker image `gnina/gnina:v1.3.3`
- GNINA release and usage reference: https://github.com/gnina/gnina/releases/tag/v1.3.3 and https://github.com/gnina/gnina
- Official Docker image listing: https://hub.docker.com/r/gnina/gnina/tags
- Open Babel: `3.2.1` (used for the initial failed PDB-to-SDF attempt only)
- RDKit: installed in the host Python environment (used to build and analyze
  the SDF and calculate RMSD)
- Host: Windows 11 environment with Ubuntu WSL2; Docker GPU passthrough enabled
- GPU: NVIDIA GeForce RTX 4060, 8188 MiB reported by `nvidia-smi`
- CUDA visible inside GNINA container: 12.6. Host PyTorch is CPU-only and was
  not used by GNINA.
- Docker image digest: `gnina/gnina@sha256:9da3dc61eef272cecb60798933a9a977d028c47024845fdf1f05a941ce5e25a2`
- CPU: Intel Core i7-14700, 20 cores / 28 logical processors reported by host
- System RAM: not established by the resource snapshot; do not infer it.
- Docker image digest: record from `docker image inspect` when available.

## Preparation scripts

Run from the repository root:

```powershell
python experiment/01_structure_validation/prepare_2iit.py
python experiment/01_structure_validation/build_872_reference_sdf.py
```

The extraction script selects Chain A protein atoms and ligand 872/9001. The
SDF builder takes chemical definition from the CCD and observed heavy-atom
coordinates from the PDB ligand instance. It does not assign an experimental
pH-dependent protonation state.

## GNINA command

The container entrypoint was overridden to invoke the GNINA executable:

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

GNINA produced nine poses. The container sees CUDA 12.6 and the RTX 4060 was
explicitly selected with `--device 0`. The run emitted a non-fatal Open Babel
warning about perceiving/kekulizing aromatic bonds. Follow-up checks isolated
the warning to Open Babel bond-order perception from the receptor PDB: direct
conversion of the CCD-based reference-ligand SDF did not emit it. GNINA
completed despite the warning; review receptor bond-order handling before
launching a large library screen.

## Result

- Poses written: 9
- Top-ranked pose: CNNscore 0.9691745639; CNNaffinity 8.0287923813;
  minimizedAffinity -8.77671 kcal/mol
- Top-ranked pose symmetry-aware, direct heavy-atom RMSD: 0.915765 Å
- RMSD definition: minimum over graph-isomorphic ligand atom mappings, without
  translation or rotation fitting; reference coordinates are the experimental
  Chain A ligand 872 coordinates.
- Per-pose results: `output/redocking_pose_metrics.csv`
- Full output: `output/2iit_872_redocked.sdf`
- GNINA log: `output/2iit_872_redocking.log`

The near-native pose in this one-ligand check supports continuing to a small
pilot, but does not validate virtual-screening enrichment, score calibration,
ADMET predictions, or other chemical classes. CNNscore and CNNaffinity are
model scores, not measured binding affinity.

## Limitations and next checks

- The extraction retains only Chain A `ATOM` records and removes waters,
  glycans, sodium, Chain B, and the crystallographic ligand from the receptor.
- No pH-specific protonation-state assignment or water-mediated interaction
  analysis was done.
- The run emitted the Open Babel warning above; follow-up checks associate it with receptor PDB parsing. Review receptor bond-order handling before scale-up.
- This step does not select the ChEMBL library size or any downstream filters.
- Before a larger run, inspect several poses, confirm GNINA's GPU/runtime and
  receptor handling, then measure throughput on a small, documented pilot set.
