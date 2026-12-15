"""Compare a diagnostic translation of pilot conformers to the reference site."""

from __future__ import annotations

import json
from pathlib import Path

from rdkit import Chem


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "02_chembl_pilot"
SOURCE = BASE / "input" / "dpp4_positive_control_pilot_24.sdf"
REFERENCE = ROOT / "experiment" / "01_structure_validation" / "input" / "2iit_872_reference.sdf"
OUTPUT = BASE / "input" / "dpp4_positive_control_pilot_24_centered.sdf"
SUMMARY = BASE / "output" / "coordinate_box_diagnostics.json"
AUTOBOX_PADDING_A = 4.0  # GNINA default for --autobox_add


def heavy_atom_coordinates(mol: Chem.Mol) -> list[tuple[float, float, float]]:
    conf = mol.GetConformer()
    return [
        tuple(float(x) for x in conf.GetAtomPosition(atom.GetIdx()))
        for atom in mol.GetAtoms()
        if atom.GetAtomicNum() > 1
    ]


def bounds(coords: list[tuple[float, float, float]]) -> dict[str, list[float]]:
    return {
        "min": [min(point[i] for point in coords) for i in range(3)],
        "max": [max(point[i] for point in coords) for i in range(3)],
    }


def main() -> None:
    ref = next(m for m in Chem.SDMolSupplier(str(REFERENCE), removeHs=True) if m)
    ref_coords = heavy_atom_coordinates(ref)
    ref_center = [sum(point[i] for point in ref_coords) / len(ref_coords) for i in range(3)]
    ref_bounds = bounds(ref_coords)
    box = {
        "min": [value - AUTOBOX_PADDING_A for value in ref_bounds["min"]],
        "max": [value + AUTOBOX_PADDING_A for value in ref_bounds["max"]],
    }

    writer = Chem.SDWriter(str(OUTPUT))
    records = []
    for mol in Chem.SDMolSupplier(str(SOURCE), removeHs=False):
        if mol is None:
            raise ValueError("Could not parse a pilot ligand SDF record.")
        coords = heavy_atom_coordinates(mol)
        center = [sum(point[i] for point in coords) / len(coords) for i in range(3)]
        shift = [ref_center[i] - center[i] for i in range(3)]
        conf = mol.GetConformer()
        for atom_idx in range(mol.GetNumAtoms()):
            point = conf.GetAtomPosition(atom_idx)
            conf.SetAtomPosition(atom_idx, tuple(point[i] + shift[i] for i in range(3)))

        shifted_coords = heavy_atom_coordinates(mol)
        ligand_bounds = bounds(shifted_coords)
        inside = all(
            ligand_bounds["min"][axis] >= box["min"][axis]
            and ligand_bounds["max"][axis] <= box["max"][axis]
            for axis in range(3)
        )
        chembl_id = mol.GetProp("molecule_chembl_id") if mol.HasProp("molecule_chembl_id") else mol.GetProp("_Name")
        mol.SetProp("coordinate_frame", "translated heavy-atom centroid to 2IIT Chain A ligand 872 centroid")
        writer.write(mol)
        records.append({"chembl_id": chembl_id, "translated_bounds_A": ligand_bounds, "all_heavy_atoms_inside_reference_box": inside})
    writer.close()

    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(
        json.dumps(
            {
                "purpose": "Diagnostic only: test translating conformer coordinates to the binding-site centroid. GNINA reports this warning during pose refinement, so this translation is not assumed to resolve it and is not the adopted production preparation.",
                "reference_ligand_centroid_A": ref_center,
                "reference_ligand_bounds_A": ref_bounds,
                "estimated_autobox_bounds_A": box,
                "autobox_add_padding_A": AUTOBOX_PADDING_A,
                "input_molecule_count": len(records),
                "centered_input_sdf": str(OUTPUT.relative_to(ROOT)),
                "molecules_with_all_heavy_atoms_inside_box": sum(row["all_heavy_atoms_inside_reference_box"] for row in records),
                "molecules_with_any_heavy_atom_outside_box": [row["chembl_id"] for row in records if not row["all_heavy_atoms_inside_reference_box"]],
                "molecules": records,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote centered ligand input: {OUTPUT.relative_to(ROOT)}")
    print(f"Wrote coordinate/box diagnostics: {SUMMARY.relative_to(ROOT)}")
    print(f"Ligands fully inside estimated autobox: {sum(row['all_heavy_atoms_inside_reference_box'] for row in records)}/{len(records)}")


if __name__ == "__main__":
    main()
