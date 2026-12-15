"""Summarize GNINA receptor and box-warning diagnostic comparisons."""

from __future__ import annotations

import json
import re
from collections import Counter
from math import sqrt
from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment" / "01_structure_validation" / "output" / "protocol_diagnostic_summary.json"
PILOT = ROOT / "experiment" / "02_chembl_pilot"
REF = ROOT / "experiment" / "01_structure_validation" / "input" / "2iit_872_reference.sdf"


def read_console(path: Path) -> str:
    raw = path.read_bytes()
    return raw.decode("utf-16") if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else raw.decode("utf-8", errors="replace")


def warning_counts(path: Path) -> dict:
    text = read_console(path)
    starts = Counter()
    retries = Counter()
    for line in text.splitlines():
        match = re.search(r"(CHEMBL\d+).*\| pose \d+ \| (initial pose not within box|ligand outside box)", line)
        if match:
            (starts if match.group(2).startswith("initial") else retries)[match.group(1)] += 1
    return {
        "initial_pose_outside_box_messages": sum(starts.values()),
        "initial_warning_compound_counts": dict(sorted(starts.items())),
        "ligand_outside_box_retry_messages": sum(retries.values()),
        "retry_compound_counts": dict(sorted(retries.items())),
        "openbabel_kekulization_warning": "Failed to kekulize aromatic bonds" in text,
    }


def pose_counts(path: Path) -> dict:
    counts = Counter()
    for mol in Chem.SDMolSupplier(str(path), removeHs=True):
        if mol is not None:
            name = mol.GetProp("CHEMBL_ID") if mol.HasProp("CHEMBL_ID") else mol.GetProp("_Name")
            counts[name] += 1
    return {
        "pose_count": sum(counts.values()),
        "compound_count": len(counts),
        "pose_counts_per_compound": dict(sorted(counts.items())),
        "all_compounds_have_nine_poses": bool(counts) and set(counts.values()) == {9},
    }


def redocking_result(path: Path, ref: Chem.Mol) -> dict:
    poses = [mol for mol in Chem.SDMolSupplier(str(path), removeHs=True) if mol is not None]
    top = poses[0]
    mappings = top.GetSubstructMatches(ref, uniquify=False, useChirality=False)
    a, b, n = ref.GetConformer(), top.GetConformer(), ref.GetNumAtoms()
    rmsd = min(
        sqrt(sum((a.GetAtomPosition(i)[axis] - b.GetAtomPosition(mapping[i])[axis]) ** 2 for i in range(n) for axis in range(3)) / n)
        for mapping in mappings
    )
    return {
        "poses": len(poses),
        "top_CNNscore": float(top.GetProp("CNNscore")),
        "top_CNNaffinity": float(top.GetProp("CNNaffinity")),
        "top_unfitted_symmetry_aware_heavy_atom_RMSD_A": rmsd,
    }


def main() -> None:
    ref = next(mol for mol in Chem.SDMolSupplier(str(REF), removeHs=True) if mol is not None)
    summary = {
        "purpose": "Check receptor parsing and whether more autobox padding changes GNINA box-refinement behavior; not a validation of screening enrichment or hit ranking.",
        "warning_definition_source": "https://github.com/gnina/gnina/blob/6fe1ce2/gninasrc/main/main.cpp",
        "pilot_box_padding_4_A": {
            **warning_counts(PILOT / "output" / "gnina_console.log"),
            **pose_counts(PILOT / "output" / "dpp4_positive_control_pilot_24_docked.sdf"),
        },
        "pilot_box_padding_8_A": {
            **warning_counts(PILOT / "output" / "gnina_autobox_add8_console.log"),
            **pose_counts(PILOT / "output" / "dpp4_positive_control_pilot_24_autobox_add8_docked.sdf"),
        },
        "centered_input_diagnostic_not_adopted": {
            **warning_counts(PILOT / "output" / "gnina_centered_console.log"),
            **pose_counts(PILOT / "output" / "dpp4_positive_control_pilot_24_centered_docked.sdf"),
        },
        "reference_redocking_raw_pdb_default_padding": redocking_result(ROOT / "experiment" / "01_structure_validation" / "output" / "2iit_872_redocked.sdf", ref),
        "reference_redocking_raw_pdb_padding_8_A": redocking_result(ROOT / "experiment" / "01_structure_validation" / "output" / "2iit_872_redocked_autobox_add8_diagnostic.sdf", ref),
        "reference_redocking_obabel_pdbqt_diagnostic": redocking_result(ROOT / "experiment" / "01_structure_validation" / "output" / "2iit_872_redocked_obabel_pdbqt_diagnostic.sdf", ref),
        "interpretation": [
            "The input-coordinate translation was not adopted; it did not reduce refinement retry messages.",
            "Padding 8 A reduced retry messages in this 24-molecule pilot, but remains a candidate setting pending runtime and broader size coverage.",
            "Open Babel emitted a warning while converting the receptor PDB to PDBQT; GNINA then read the PDBQT without the warning and gave the same single-ligand redocking metrics. This does not establish that the warning is harmless.",
        ],
    }
    OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
