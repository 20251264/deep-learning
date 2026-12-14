"""Build a crystal-pose SDF using CCD bond orders and 2IIT coordinates.

Run from the repository root after prepare_2iit.py:
    python experiment/01_structure_validation/build_872_reference_sdf.py

The CCD supplies chemical connectivity/stereochemistry; the heavy-atom
coordinates are taken from the Chain A co-crystal ligand in 2IIT.pdb.
"""

from __future__ import annotations

import shlex
from pathlib import Path

from rdkit import Chem
from rdkit.Chem.rdMolDescriptors import CalcMolFormula


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "experiment" / "01_structure_validation" / "input"
CCD_PATH = INPUT / "872_ccd.cif"
LIGAND_PDB = INPUT / "2iit_872_chainA_reference.pdb"
OUTPUT = INPUT / "2iit_872_reference.sdf"


def read_loop(path: Path, category: str) -> tuple[list[str], list[list[str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    for start, line in enumerate(lines):
        if line.strip() != "loop_":
            continue
        tags: list[str] = []
        i = start + 1
        while i < len(lines) and lines[i].lstrip().startswith("_"):
            tags.append(lines[i].strip())
            i += 1
        if not tags or not all(tag.startswith(category) for tag in tags):
            continue
        rows: list[list[str]] = []
        while i < len(lines):
            row = lines[i].strip()
            if not row or row.startswith("#") or row == "loop_" or row.startswith("_"):
                break
            values = shlex.split(row)
            if len(values) != len(tags):
                raise ValueError(f"Unexpected CIF row width in {category}: {row}")
            rows.append(values)
            i += 1
        return tags, rows
    raise ValueError(f"Could not find a CIF loop for {category}")


def main() -> None:
    atom_tags, atom_rows = read_loop(CCD_PATH, "_chem_comp_atom.")
    bond_tags, bond_rows = read_loop(CCD_PATH, "_chem_comp_bond.")
    atom_index = {name: i for i, name in enumerate(atom_tags)}
    bond_index = {name: i for i, name in enumerate(bond_tags)}

    pdb_coordinates: dict[str, tuple[str, tuple[float, float, float]]] = {}
    for line in LIGAND_PDB.read_text(encoding="ascii").splitlines():
        if line[:6].strip() != "HETATM":
            continue
        name = line[12:16].strip()
        element = line[76:78].strip().upper()
        xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
        if name in pdb_coordinates:
            raise ValueError(f"Duplicate atom name in selected ligand: {name}")
        pdb_coordinates[name] = (element, xyz)

    heavy_rows = [row for row in atom_rows if row[atom_index["_chem_comp_atom.type_symbol"]].upper() != "H"]
    ccd_names = {row[atom_index["_chem_comp_atom.atom_id"]] for row in heavy_rows}
    if ccd_names != set(pdb_coordinates):
        raise ValueError(
            "PDB/CCD heavy atom name mismatch: "
            f"only_in_CCD={sorted(ccd_names - set(pdb_coordinates))}, "
            f"only_in_PDB={sorted(set(pdb_coordinates) - ccd_names)}"
        )

    rw = Chem.RWMol()
    name_to_idx: dict[str, int] = {}
    chiral_centers: list[tuple[int, str]] = []
    for row in heavy_rows:
        name = row[atom_index["_chem_comp_atom.atom_id"]]
        symbol = row[atom_index["_chem_comp_atom.type_symbol"]].capitalize()
        charge_text = row[atom_index["_chem_comp_atom.charge"]]
        atom = Chem.Atom(symbol)
        atom.SetFormalCharge(int(charge_text))
        atom.SetProp("atom_name", name)
        if row[atom_index["_chem_comp_atom.pdbx_aromatic_flag"]].upper() == "Y":
            atom.SetIsAromatic(True)
        stereo = row[atom_index["_chem_comp_atom.pdbx_stereo_config"]]
        if stereo in {"R", "S"}:
            atom.SetChiralTag(Chem.ChiralType.CHI_TETRAHEDRAL_CW)
            chiral_centers.append((len(name_to_idx), stereo))
        name_to_idx[name] = rw.AddAtom(atom)

    for row in bond_rows:
        left = row[bond_index["_chem_comp_bond.atom_id_1"]]
        right = row[bond_index["_chem_comp_bond.atom_id_2"]]
        if left not in name_to_idx or right not in name_to_idx:
            continue
        order = row[bond_index["_chem_comp_bond.value_order"]].upper()
        aromatic = row[bond_index["_chem_comp_bond.pdbx_aromatic_flag"]].upper() == "Y"
        bond_type = {
            "SING": Chem.BondType.SINGLE,
            "DOUB": Chem.BondType.DOUBLE,
            "TRIP": Chem.BondType.TRIPLE,
        }.get(order)
        if aromatic:
            bond_type = Chem.BondType.AROMATIC
        if bond_type is None:
            raise ValueError(f"Unsupported CCD bond order: {order}")
        rw.AddBond(name_to_idx[left], name_to_idx[right], bond_type)

    mol = rw.GetMol()
    Chem.SanitizeMol(mol)
    for atom_idx, expected in chiral_centers:
        atom = mol.GetAtomWithIdx(atom_idx)
        Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
        observed = atom.GetProp("_CIPCode") if atom.HasProp("_CIPCode") else None
        if observed != expected:
            atom.InvertChirality()
            Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
            observed = atom.GetProp("_CIPCode") if atom.HasProp("_CIPCode") else None
        if observed != expected:
            raise ValueError(f"Could not set CCD stereochemistry at atom {atom_idx}")

    conf = Chem.Conformer(mol.GetNumAtoms())
    conf.Set3D(True)
    for atom in mol.GetAtoms():
        name = atom.GetProp("atom_name")
        _element, xyz = pdb_coordinates[name]
        conf.SetAtomPosition(atom.GetIdx(), xyz)
    mol.AddConformer(conf, assignId=True)
    mol.SetProp("_Name", "2IIT Chain A ligand 872 (crystal heavy-atom coordinates)")
    mol.SetProp("PDB_ID", "2IIT")
    mol.SetProp("PDB_CHAIN", "A")
    mol.SetProp("PDB_COMPONENT_ID", "872")
    mol.SetProp("PDB_RESIDUE_NUMBER", "9001")
    mol.SetProp("CCD_SOURCE", "https://files.rcsb.org/ligands/download/872.cif")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    writer = Chem.SDWriter(str(OUTPUT))
    writer.write(mol)
    writer.close()

    parsed = Chem.SDMolSupplier(str(OUTPUT), removeHs=False)[0]
    if parsed is None or parsed.GetNumAtoms() != 28:
        raise RuntimeError("Generated reference SDF failed the 28-heavy-atom parse check.")
    print(f"CCD atoms: {len(atom_rows)} (including hydrogen definitions)")
    print(f"PDB/CCD matched heavy atoms: {parsed.GetNumAtoms()}")
    print(f"Molecular formula: {CalcMolFormula(parsed)}")
    print(f"Isomeric SMILES: {Chem.MolToSmiles(parsed, isomericSmiles=True)}")
    print(f"Wrote: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
