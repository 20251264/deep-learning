"""Split the fixed 100-compound benchmark SDF into reproducible worker inputs."""

from __future__ import annotations

from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment" / "03_screening_library" / "output"
SOURCE = OUT / "full_catalog_docking_benchmark_100.sdf"


def write_parts(molecules: list[Chem.Mol], sizes: list[int], pattern: str) -> None:
    offset = 0
    for part, size in enumerate(sizes, start=1):
        path = OUT / pattern.format(part=part)
        writer = Chem.SDWriter(str(path))
        for mol in molecules[offset : offset + size]:
            writer.write(mol)
        writer.close()
        offset += size
    if offset != len(molecules):
        raise ValueError(f"Wrote {offset} of {len(molecules)} benchmark molecules")


def main() -> None:
    molecules = [mol for mol in Chem.SDMolSupplier(str(SOURCE), removeHs=False) if mol is not None]
    if len(molecules) != 100:
        raise ValueError(f"Expected 100 prepared molecules, found {len(molecules)}")
    write_parts(molecules, [50, 50], "full_catalog_docking_benchmark_50_part{part}.sdf")
    write_parts(molecules, [34, 33, 33], "full_catalog_docking_benchmark_3way_part{part}.sdf")
    write_parts(molecules, [10] * 10, "full_catalog_docking_benchmark_fast_10way_part{part}.sdf")
    write_parts(molecules, [5] * 20, "full_catalog_docking_benchmark_gnina_20way_part{part}.sdf")
    print("100개 고정 표본을 2·3·10·20개 작업 비교용 입력으로 나눴습니다.")


if __name__ == "__main__":
    main()
