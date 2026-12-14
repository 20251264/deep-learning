# Experiment records

`experiment/` stores inputs, outputs, execution details, and visualization-ready tables for the DPP-4 virtual-screening project. Calculated scores are model outputs and must not be described as experimentally confirmed efficacy.

## Current status

| Stage | Status | Record |
| --- | --- | --- |
| Target and structure selection | Complete: human DPP-4, PDB 2IIT Chain A, ligand 872 reference site | `../skill/project_brief.md`, `01_structure_validation/` |
| GNINA reference-ligand redocking | Complete: 9 poses; top pose direct symmetry-aware heavy-atom RMSD 0.916 Å | `01_structure_validation/METADATA.md` |
| ChEMBL data handling and runtime pilot | Complete: 24 known-active positive controls, 216 poses; no missing outputs | `02_chembl_pilot/METADATA.md` |
| Broad virtual-screening set and downstream property/ADMET filters | Not selected or run | Scope/model/cutoffs remain to be justified before a large run |
| Final candidate | Not established | Pilot controls are not candidate hits |

## Key pilot caveats

- The ChEMBL pilot consists of known actives selected for DPP-4 IC50 and structural diversity. It is useful for pipeline and throughput checks, not an unbiased screening benchmark or candidate ranking.
- GNINA emitted a non-fatal Open Babel aromatic-bond kekulization warning associated with receptor PDB parsing. It completed the pilot; receptor bond-order handling needs review before scaling up.
- GNINA reported 26 initial-pose-outside-box messages across 24 unique compounds. All 24 returned nine poses; this does not prove docking accuracy.
- The approximately 223-day sequential arithmetic extrapolation to the full 2.92M ChEMBL catalog comes from only 24 biased controls, includes Docker startup, and is explicitly not a forecast.

## Repository layout

```text
experiment/
  structures/                 # selected and comparison PDB structures
  01_structure_validation/    # receptor/reference ligand preparation and redocking
  02_chembl_pilot/            # ChEMBL activity snapshot, 24-control pilot, docking outputs
```

Each stage directory contains scripts, inputs, outputs, and a `METADATA.md` with provenance, software, settings, results, and limitations. Consult `../skill/project_brief.md` for decisions that remain open.
