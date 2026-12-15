"""Stream ChEMBL 37 chemreps and apply inexpensive, reproducible filters."""

from __future__ import annotations

import argparse
import csv
import hashlib
import gzip
import itertools
import json
import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import Crippen, Descriptors, Lipinski


ROOT = Path(__file__).resolve().parents[2]
rdBase.DisableLog("rdApp.warning")
BASE = ROOT / "experiment" / "03_screening_library"
ACTIVE_JSON = BASE / "input" / "chembl37_dpp4_pchembl_ge6_activities.json"
PILOT_CSV = ROOT / "experiment" / "02_chembl_pilot" / "input" / "dpp4_positive_control_pilot_24.csv"
ALLOWED_ELEMENTS = {"C", "N", "O", "S", "P", "F", "Cl", "Br", "I"}
MOTIFS = {
    "nitrile": "[C]#[N]",
    "aldehyde": "[CX3H1](=O)[#6]",
    "acyl_halide": "[CX3](=O)[Cl,Br,I]",
    "epoxide": "[C;R]1[O;R][C;R]1",
    "alpha_beta_unsaturated_carbonyl": "[C]=[C]-[C](=O)",
}
_QUERIES = {name: Chem.MolFromSmarts(smarts) for name, smarts in MOTIFS.items()}


def evaluate_chunk(rows: list[tuple[str, str]], known_active: set[str]) -> tuple[list[dict], dict[str, int]]:
    output: list[dict] = []
    counts = {
        "records_seen": 0,
        "known_potent_or_control": 0,
        "invalid_structure": 0,
        "multicomponent": 0,
        "heavy_atoms_outside_15_50": 0,
        "charge_outside_minus1_plus1": 0,
        "unsupported_element": 0,
        "mw_outside_200_500": 0,
        "alogp_outside_minus1_5": 0,
        "ro5_violations": 0,
        "passed": 0,
    }
    for chembl_id, smiles in rows:
        counts["records_seen"] += 1
        if chembl_id in known_active:
            counts["known_potent_or_control"] += 1
            continue
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            counts["invalid_structure"] += 1
            continue
        if len(Chem.GetMolFrags(mol)) != 1:
            counts["multicomponent"] += 1
            continue
        heavy = mol.GetNumHeavyAtoms()
        if not 15 <= heavy <= 50:
            counts["heavy_atoms_outside_15_50"] += 1
            continue
        charge = sum(atom.GetFormalCharge() for atom in mol.GetAtoms())
        if not -1 <= charge <= 1:
            counts["charge_outside_minus1_plus1"] += 1
            continue
        elements = {atom.GetSymbol() for atom in mol.GetAtoms()}
        if not elements <= ALLOWED_ELEMENTS:
            counts["unsupported_element"] += 1
            continue
        mw = Descriptors.MolWt(mol)
        if not 200 <= mw <= 500:
            counts["mw_outside_200_500"] += 1
            continue
        alogp = Crippen.MolLogP(mol)
        if not -1 <= alogp <= 5:
            counts["alogp_outside_minus1_5"] += 1
            continue
        hbd = Lipinski.NumHDonors(mol)
        hba = Lipinski.NumHAcceptors(mol)
        if hbd > 5 or hba > 10:
            counts["ro5_violations"] += 1
            continue
        flags = {name: int(mol.HasSubstructMatch(query)) for name, query in _QUERIES.items()}
        counts["passed"] += 1
        output.append({
            "molecule_chembl_id": chembl_id,
            "canonical_smiles": Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True),
            "mw_rdkit": round(mw, 4),
            "alogp_rdkit": round(alogp, 4),
            "hbd": hbd,
            "hba": hba,
            "heavy_atom_count": heavy,
            "net_formal_charge": charge,
            **flags,
        })
    return output, counts


def read_known_active_ids() -> set[str]:
    data = json.loads(ACTIVE_JSON.read_text(encoding="utf-8"))
    ids = {
        row["molecule_chembl_id"]
        for row in data["activities"]
        if row.get("molecule_chembl_id") and float(row.get("pchembl_value") or 0) >= 6
    }
    with PILOT_CSV.open(encoding="utf-8", newline="") as handle:
        ids.update(row["molecule_chembl_id"] for row in csv.DictReader(handle))
    return ids


def chunks(reader: csv.DictReader, size: int):
    chunk = []
    for row in reader:
        chunk.append((row["chembl_id"], row["canonical_smiles"]))
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path, help="ChEMBL 37 chemreps .txt or .txt.gz")
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--chunk-size", type=int, default=5000)
    args = parser.parse_args()
    if args.workers < 1 or args.chunk_size < 100:
        parser.error("--workers must be positive and --chunk-size must be at least 100")

    OUTPUT = BASE / "output"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT / "chembl37_full_catalog_prefiltered_candidates.csv.gz"
    known = read_known_active_ids()
    source_hash = hashlib.sha256()
    with args.input.open("rb") as source_bytes:
        for block in iter(lambda: source_bytes.read(8 * 1024 * 1024), b""):
            source_hash.update(block)
    totals: dict[str, int] = {}
    started = time.time()
    opener = gzip.open if args.input.suffix == ".gz" else open
    fieldnames = [
        "molecule_chembl_id", "canonical_smiles", "mw_rdkit", "alogp_rdkit", "hbd", "hba",
        "heavy_atom_count", "net_formal_charge", *MOTIFS,
    ]
    context = multiprocessing.get_context("spawn")
    with opener(args.input, "rt", encoding="utf-8", newline="") as source, gzip.open(out_path, "wt", encoding="utf-8", newline="", compresslevel=6) as dest:
        reader = csv.DictReader(source, delimiter="\t")
        writer = csv.DictWriter(dest, fieldnames=fieldnames)
        writer.writeheader()
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=context) as pool:
            for index, (kept, counts) in enumerate(pool.map(evaluate_chunk, chunks(reader, args.chunk_size), itertools.repeat(known)), start=1):
                for key, value in counts.items():
                    totals[key] = totals.get(key, 0) + value
                writer.writerows(kept)
                if index % 20 == 0:
                    print(json.dumps({"chunks": index, "records_seen": totals.get("records_seen", 0), "passed": totals.get("passed", 0), "elapsed_seconds": round(time.time() - started, 1)}), flush=True)

    summary = {
        "source": "ChEMBL 37 chemreps flat file",
        "source_release": "ChEMBL_37",
        "source_file_sha256": source_hash.hexdigest(),
        "catalog_reported_compounds": 2921148,
        "catalog_records_without_structure_in_chemreps": 23329,
        "known_potent_DPP4_or_controls_excluded": len(known),
        "filters": {
            "RDKit_MW_Da": [200, 500], "RDKit_MolLogP": [-1, 5], "Lipinski_violations": 0,
            "single_component": True, "heavy_atoms": [15, 50], "net_formal_charge": [-1, 1],
            "allowed_elements": sorted(ALLOWED_ELEMENTS),
            "reactive_motifs_are_flagged_not_excluded": list(MOTIFS),
        },
        "counts": totals,
        "elapsed_seconds": round(time.time() - started, 2),
        "candidate_file": str(out_path.relative_to(ROOT)),
        "note": "RDKit descriptor values are not identical by definition to ChEMBL's stored descriptors; this is a local reproducible filter over the full catalog, not the exact ChEMBL API filter population.",
    }
    (OUTPUT / "full_catalog_prefilter_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
