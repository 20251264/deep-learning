"""Download a versioned, bounded DPP-4 activity set from ChEMBL Web Services."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiment" / "02_chembl_pilot" / "input" / "chembl_dpp4_ic50_pchembl_ge7.json"
BASE = "https://www.ebi.ac.uk/chembl/api/data"
PAGE_SIZE = 1000
FILTERS = {
    "target_chembl_id": "CHEMBL284",
    "standard_type": "IC50",
    "standard_units": "nM",
    "pchembl_value__gte": "7",
    "potential_duplicate": "0",
    "limit": str(PAGE_SIZE),
}


def get_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "DPP4-virtual-screening-course-project/1.0"})
    with urlopen(request, timeout=45) as response:
        return json.load(response)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    status = get_json(f"{BASE}/status.json")
    activities: list[dict] = []
    total = None
    offset = 0
    while total is None or offset < total:
        params = {**FILTERS, "offset": str(offset)}
        payload = get_json(f"{BASE}/activity.json?{urlencode(params)}")
        total = int(payload["page_meta"]["total_count"])
        batch = payload.get("activities", [])
        activities.extend(batch)
        print(f"Fetched {len(activities)} / {total} activity rows")
        if not batch:
            break
        offset += len(batch)
        time.sleep(0.2)

    snapshot = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "chembl_db_version": status.get("chembl_db_version"),
        "chembl_release_date": status.get("chembl_release_date"),
        "target_chembl_id": "CHEMBL284",
        "query_filters": FILTERS,
        "api_endpoint": f"{BASE}/activity.json",
        "reported_total_count": total,
        "retrieved_row_count": len(activities),
        "activities": activities,
    }
    OUT.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    print(f"ChEMBL release: {snapshot['chembl_db_version']} ({snapshot['chembl_release_date']})")
    print(f"Wrote: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
