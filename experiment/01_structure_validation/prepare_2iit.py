"""Extract the selected DPP-4 chain and its co-crystal reference ligand.

Run from the repository root with:
    python experiment/01_structure_validation/prepare_2iit.py

This performs a deterministic record-level extraction only. It does not add
hydrogens, assign protonation states, or claim that the receptor is ready for
production screening.
"""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "experiment" / "structures" / "2IIT.pdb"
OUT = ROOT / "experiment" / "01_structure_validation" / "input"
LIGAND_RESNAME = "872"
LIGAND_CHAIN = "A"
LIGAND_RESSEQ = "9001"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lines = SOURCE.read_text(encoding="ascii", errors="replace").splitlines()

    protein = []
    ligand = []
    for line in lines:
        record = line[:6].strip()
        if record == "ATOM" and len(line) >= 22 and line[21] == "A":
            altloc = line[16]
            if altloc in (" ", "A"):
                # Keep the primary alternate conformation and normalize its ID.
                protein.append(line[:16] + " " + line[17:])
        elif (
            record == "HETATM"
            and len(line) >= 26
            and line[17:20].strip() == LIGAND_RESNAME
            and line[21] == LIGAND_CHAIN
            and line[22:26].strip() == LIGAND_RESSEQ
        ):
            ligand.append(line)

    if not protein:
        raise RuntimeError("No Chain A protein ATOM records were found.")
    if not ligand:
        raise RuntimeError("The Chain A residue 872/9001 ligand was not found.")

    ligand_serials = {int(line[6:11]) for line in ligand}
    conect = []
    for line in lines:
        if line[:6].strip() != "CONECT" or len(line) < 11:
            continue
        fields = [line[i : i + 5].strip() for i in range(6, len(line), 5)]
        fields = [field for field in fields if field]
        if not fields:
            continue
        source_serial = int(fields[0])
        targets = [int(value) for value in fields[1:] if int(value) in ligand_serials]
        if source_serial in ligand_serials and targets:
            conect.append(
                "CONECT" + f"{source_serial:5d}" + "".join(f"{target:5d}" for target in targets)
            )

    receptor_path = OUT / "2iit_chainA_receptor_raw.pdb"
    ligand_path = OUT / "2iit_872_chainA_reference.pdb"
    receptor_path.write_text("\n".join(protein + ["TER", "END", ""]), encoding="ascii")
    ligand_path.write_text("\n".join(ligand + conect + ["END", ""]), encoding="ascii")

    print(f"Source: {SOURCE.relative_to(ROOT)}")
    print(f"Receptor ATOM records: {len(protein)}")
    print(f"Reference ligand HETATM records: {len(ligand)}")
    print(f"Ligand CONECT records: {len(conect)}")
    print(f"Wrote: {receptor_path.relative_to(ROOT)}")
    print(f"Wrote: {ligand_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
