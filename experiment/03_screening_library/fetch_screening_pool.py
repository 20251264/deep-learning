"""Fetch a seeded, drug-like ChEMBL pool and known potent DPP-4 records."""

from __future__ import annotations

import concurrent.futures
import csv
import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment" / "03_screening_library" / "input"
BASE = "https://www.ebi.ac.uk/chembl/api/data"
SEED = 20261215
PAGE_SIZE = 1000
RANDOM_PAGE_COUNT = 6
MAX_WORKERS = 3

MOLECULE_FILTERS = {
    "molecule_properties__num_ro5_violations": "0",
    "molecule_properties__mw_freebase__gte": "200",
    "molecule_properties__mw_freebase__lte": "500",
    "molecule_properties__alogp__gte": "-1",
    "molecule_properties__alogp__lte": "5",
    "order_by": "molecule_chembl_id",
}
ACTIVE_FILTERS = {
    "target_chembl_id": "CHEMBL284",
    "pchembl_value__gte": "6",
    "standard_flag": "1",
    "potential_duplicate": "0",
    "order_by": "molecule_chembl_id",
}


def get_json(path: str, params: dict[str, str] | None = None) -> dict:
    query = f"?{urlencode(params)}" if params else ""
    url = f"{BASE}/{path}{query}"
    last_error = None
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "DPP4-course-project/1.0"})
            with urlopen(request, timeout=60) as response:
                return json.load(response)
        except Exception as exc:  # transient API errors are retried with backoff
            last_error = exc
            if attempt == 2:
                break
            time.sleep(2 ** attempt)
    raise RuntimeError(f"ChEMBL request failed after retries: {url}") from last_error


def extract_molecule(row: dict, offset: int) -> dict:
    structures = row.get("molecule_structures") or {}
    props = row.get("molecule_properties") or {}
    return {
        "molecule_chembl_id": row.get("molecule_chembl_id"),
        "canonical_smiles": structures.get("canonical_smiles"),
        "molecule_type": row.get("molecule_type"),
        "max_phase": row.get("max_phase"),
        "inorganic_flag": row.get("inorganic_flag"),
        "biotherapeutic": row.get("biotherapeutic"),
        "mw_freebase": props.get("mw_freebase"),
        "alogp": props.get("alogp"),
        "hba": props.get("hba"),
        "hbd": props.get("hbd"),
        "psa": props.get("psa"),
        "num_ro5_violations": props.get("num_ro5_violations"),
        "sample_page_offset": offset,
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    status = get_json("status.json")
    version = status.get("chembl_db_version")
    if version != "ChEMBL_37":
        raise RuntimeError(f"Expected ChEMBL_37 for this documented sample, received {version!r}.")

    count_query = get_json(
        "molecule.json",
        {**MOLECULE_FILTERS, "limit": "1", "offset": "0"},
    )
    eligible_count = int(count_query["page_meta"]["total_count"])
    page_count = (eligible_count + PAGE_SIZE - 1) // PAGE_SIZE
    rng = random.Random(SEED)
    page_indices = sorted(rng.sample(range(page_count), RANDOM_PAGE_COUNT))
    offsets = [index * PAGE_SIZE for index in page_indices]

    def fetch_page(offset: int) -> tuple[int, list[dict]]:
        data = get_json(
            "molecule.json",
            {**MOLECULE_FILTERS, "limit": str(PAGE_SIZE), "offset": str(offset)},
        )
        return offset, [extract_molecule(row, offset) for row in data.get("molecules", [])]

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        page_results = sorted(executor.map(fetch_page, offsets), key=lambda item: item[0])
    rows = [row for _, page in page_results for row in page]

    active_count_query = get_json(
        "activity.json",
        {**ACTIVE_FILTERS, "limit": "1", "offset": "0"},
    )
    activity_count = int(active_count_query["page_meta"]["total_count"])
    activity_offsets = list(range(0, activity_count, PAGE_SIZE))

    def fetch_activity_page(offset: int) -> list[dict]:
        data = get_json(
            "activity.json",
            {**ACTIVE_FILTERS, "limit": str(PAGE_SIZE), "offset": str(offset)},
        )
        return data.get("activities", [])

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        activity_pages = list(executor.map(fetch_activity_page, activity_offsets))
    activities = [row for page in activity_pages for row in page]

    pool_path = OUT / "chembl37_random_druglike_pool.csv"
    with pool_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    active_path = OUT / "chembl37_dpp4_pchembl_ge6_activities.json"
    active_snapshot = {
        "chembl_db_version": version,
        "chembl_release_date": status.get("chembl_release_date"),
        "query": ACTIVE_FILTERS,
        "expected_activity_rows": activity_count,
        "retrieved_activity_rows": len(activities),
        "activities": activities,
    }
    active_path.write_text(json.dumps(active_snapshot, separators=(",", ":")), encoding="utf-8")

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "chembl_db_version": version,
        "chembl_release_date": status.get("chembl_release_date"),
        "catalog_distinct_compound_count": status.get("disinct_compounds"),
        "molecule_query_filters": MOLECULE_FILTERS,
        "molecule_query_total_eligible": eligible_count,
        "sampling_seed": SEED,
        "sampling_method": "6 non-overlapping 1000-record offset pages selected uniformly without replacement from the ordered eligible ChEMBL result set; MaxMin selection is performed in the next script.",
        "random_page_offsets": offsets,
        "raw_pool_rows": len(rows),
        "known_potent_target_activity_query": ACTIVE_FILTERS,
        "known_potent_target_activity_rows": len(activities),
        "files": [str(pool_path.relative_to(ROOT)), str(active_path.relative_to(ROOT))],
    }
    (OUT / "sampling_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
