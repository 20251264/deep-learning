"""Compute symmetry-aware, unfitted heavy-atom RMSD for GNINA poses."""

import csv
from math import sqrt
from pathlib import Path

from rdkit import Chem


ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "experiment" / "01_structure_validation" / "input" / "2iit_872_reference.sdf"
DOCKED = ROOT / "experiment" / "01_structure_validation" / "output" / "2iit_872_redocked.sdf"
CSV_PATH = ROOT / "experiment" / "01_structure_validation" / "output" / "redocking_pose_metrics.csv"


def direct_rmsd(reference: Chem.Mol, pose: Chem.Mol) -> float:
    """Minimum RMSD over graph-isomorphic atom mappings; no coordinate fitting."""
    mappings = pose.GetSubstructMatches(reference, uniquify=False, useChirality=False)
    if not mappings:
        raise ValueError("Reference molecule graph did not match the docked pose.")
    ref_conf = reference.GetConformer()
    pose_conf = pose.GetConformer()
    n = reference.GetNumAtoms()
    return min(
        sqrt(
            sum(
                sum(
                    (ref_conf.GetAtomPosition(i)[axis] - pose_conf.GetAtomPosition(target)[axis]) ** 2
                    for axis in range(3)
                )
                for i, target in enumerate(mapping)
            )
            / n
        )
        for mapping in mappings
    )


def prop(mol: Chem.Mol, name: str) -> str:
    return mol.GetProp(name) if mol.HasProp(name) else ""


def main() -> None:
    ref = Chem.SDMolSupplier(str(REFERENCE), removeHs=True)[0]
    poses = [mol for mol in Chem.SDMolSupplier(str(DOCKED), removeHs=True) if mol is not None]
    if ref is None or not poses:
        raise RuntimeError("Could not load reference ligand or GNINA poses.")
    rows = []
    for rank, pose in enumerate(poses, start=1):
        rows.append(
            {
                "rank": rank,
                "heavy_atom_count": pose.GetNumAtoms(),
                "direct_symmetry_aware_heavy_atom_RMSD_A": f"{direct_rmsd(ref, pose):.6f}",
                "minimizedAffinity_kcal_mol": prop(pose, "minimizedAffinity"),
                "CNNscore": prop(pose, "CNNscore"),
                "CNNaffinity": prop(pose, "CNNaffinity"),
                "CNN_VS": prop(pose, "CNN_VS"),
            }
        )
    with CSV_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Reference heavy atoms: {ref.GetNumAtoms()}")
    print(f"Docked poses analyzed: {len(rows)}")
    print(f"Top pose direct symmetry-aware RMSD: {rows[0]['direct_symmetry_aware_heavy_atom_RMSD_A']} angstrom")
    print(f"Top pose GNINA CNNscore: {rows[0]['CNNscore']}")
    print(f"Wrote: {CSV_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
