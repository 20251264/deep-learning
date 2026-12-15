"""Run GNINA on prepared queue chunks with resumable per-chunk outputs."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import time
from pathlib import Path

from rdkit import Chem, rdBase


rdBase.DisableLog("rdApp.warning")
ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiment" / "03_screening_library"
RECEPTOR = ROOT / "experiment" / "01_structure_validation" / "input" / "2iit_chainA_receptor_raw.pdb"
REFERENCE = ROOT / "experiment" / "01_structure_validation" / "input" / "2iit_872_reference.sdf"
IMAGE = "gnina/gnina:v1.3.3"


def run_chunk(args: tuple[Path, Path, Path, int, int]) -> dict:
    sdf_path, output_path, log_path, cpu, seed = args
    if output_path.exists() and output_path.stat().st_size > 0:
        return {"input": sdf_path.name, "output": output_path.name, "status": "skipped_existing"}
    command = [
        "docker", "run", "--rm", "--gpus", "all",
        "--mount", f"type=bind,source={ROOT},target=/work",
        "-w", "/work", IMAGE, "gnina",
        "--receptor", "/work/experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb",
        "--ligand", f"/work/{sdf_path.relative_to(ROOT).as_posix()}",
        "--autobox_ligand", "/work/experiment/01_structure_validation/input/2iit_872_reference.sdf",
        "--autobox_add", "8", "--exhaustiveness", "4", "--num_modes", "3",
        "--cnn_scoring", "rescore", "--device", "0", "--cpu", str(cpu),
        "--seed", str(seed), "--out", f"/work/{output_path.relative_to(ROOT).as_posix()}",
    ]
    started = time.time()
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    log_path.write_text(completed.stdout + "\n--- STDERR ---\n" + completed.stderr, encoding="utf-8", errors="replace")
    status = "completed" if completed.returncode == 0 and output_path.exists() else "failed"
    return {
        "input": sdf_path.name,
        "output": output_path.name,
        "status": status,
        "return_code": completed.returncode,
        "elapsed_seconds": round(time.time() - started, 2),
        "log": log_path.name,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="qsar_ge7_pilot10")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--cpu-per-worker", type=int, default=2)
    parser.add_argument("--max-chunks", type=int, default=0, help="0 runs every prepared chunk")
    args = parser.parse_args()
    run_dir = BASE / "output" / "dpp4_gnina_queue" / args.run_id
    manifest_path = run_dir / "preparation_manifest.json"
    prep = json.loads(manifest_path.read_text(encoding="utf-8"))
    chunks = prep["chunks"]
    if args.max_chunks:
        chunks = chunks[:args.max_chunks]
    tasks = []
    for index, chunk in enumerate(chunks, start=1):
        sdf_path = run_dir / chunk["file"]
        output_path = run_dir / f"{sdf_path.stem}_gnina.sdf"
        log_path = run_dir / f"{sdf_path.stem}_gnina.log"
        tasks.append((sdf_path, output_path, log_path, args.cpu_per_worker, 20261216 + index))

    results = []
    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_chunk, task): task[0].name for task in tasks}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            done = len(results)
            if done % max(1, args.workers) == 0 or done == len(tasks):
                print(f"Finished GNINA chunks {done:,}/{len(tasks):,}", flush=True)

    result_by_input = {result["input"]: result for result in results}
    ordered_results = [result_by_input[task[0].name] for task in tasks]
    run_summary = {
        "run_id": args.run_id,
        "gnina_image": IMAGE,
        "workers": args.workers,
        "cpu_per_worker": args.cpu_per_worker,
        "exhaustiveness": 4,
        "num_modes": 3,
        "cnn_scoring": "rescore",
        "receptor": str(RECEPTOR.relative_to(ROOT)),
        "autobox_reference": str(REFERENCE.relative_to(ROOT)),
        "autobox_add_angstrom": 8,
        "requested_chunks": len(tasks),
        "completed_chunks": sum(result["status"] in {"completed", "skipped_existing"} for result in ordered_results),
        "failed_chunks": [result for result in ordered_results if result["status"] == "failed"],
        "elapsed_seconds": round(time.time() - start, 2),
        "chunk_results": ordered_results,
    }
    (run_dir / "gnina_run_summary.json").write_text(json.dumps(run_summary, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in run_summary.items() if key != "chunk_results"}, indent=2))


if __name__ == "__main__":
    main()
