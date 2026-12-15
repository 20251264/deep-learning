"""Fetch ChEMBL 37 standardized, nonduplicate DPP-4 activities with pChEMBL."""

from __future__ import annotations

import concurrent.futures
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment" / "03_screening_library" / "input"
BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
PAGE_SIZE = 1000
MAX_WORKERS = 3
QUERY = {
    "target_chembl_id": "CHEMBL284",
    "standard_flag": "1",
    "potential_duplicate": "0",
    "pchembl_value__lt": "6",
    "order_by": "activity_id",
    "only": ",".join([
        "activity_id", "molecule_chembl_id",
        "standard_type", "standard_relation", "standard_value", "standard_units", "pchembl_value",
        "assay_chembl_id", "assay_type", "bao_endpoint", "data_validity_comment", "activity_comment",
        "document_chembl_id", "src_id", "confidence_score", "standard_flag", "potential_duplicate",
        "target_chembl_id",
    ]),
}


def fetch_json(resource: str, params: dict[str, str] | None = None) -> dict:
    query = f"?{urlencode(params)}" if params else ""
    url = f"{BASE_URL}/{resource}{query}"
    last_error = None
    for attempt in range(4):
        try:
            request = Request(url, headers={"User-Agent": "DPP4-course-project/1.0"})
            with urlopen(request, timeout=90) as response:
                return json.load(response)
        except Exception as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(2**attempt)
    raise RuntimeError(f"Could not fetch ChEMBL resource after retries: {url}") from last_error


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    status = fetch_json("status.json")
    if status.get("chembl_db_version") != "ChEMBL_37":
        raise RuntimeError(f"Expected ChEMBL_37, got {status.get('chembl_db_version')!r}")
    first = fetch_json("activity.json", {**QUERY, "limit": "1", "offset": "0"})
    total = int(first["page_meta"]["total_count"])
    offsets = list(range(0, total, PAGE_SIZE))

    def fetch_page(offset: int) -> tuple[int, list[dict]]:
        data = fetch_json("activity.json", {**QUERY, "limit": str(PAGE_SIZE), "offset": str(offset)})
        return offset, data.get("activities", [])

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        pages = sorted(pool.map(fetch_page, offsets), key=lambda item: item[0])
    activities = [activity for _, page in pages for activity in page]
    if len(activities) != total:
        raise RuntimeError(f"Incomplete activity snapshot: expected {total}, got {len(activities)}")
    snapshot = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "chembl_db_version": status.get("chembl_db_version"),
        "chembl_release_date": status.get("chembl_release_date"),
        "query": QUERY,
        "expected_activity_rows": total,
        "retrieved_activity_rows": len(activities),
        "activities": activities,
    }
    path = OUT / "chembl37_dpp4_pchembl_lt6_activities.json"
    path.write_text(json.dumps(snapshot, separators=(",", ":")), encoding="utf-8")
    print(json.dumps({key: value for key, value in snapshot.items() if key != "activities"}, indent=2))
    print(f"Saved: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
