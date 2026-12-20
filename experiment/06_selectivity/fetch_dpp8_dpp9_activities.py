#!/usr/bin/env python3
"""DPP-8(CHEMBL4657)·DPP-9(CHEMBL4793) IC50 활성자료 수집.

DPP-4 학습자료(`03_screening_library/fetch_dpp4_activity_training_data.py`)와
같은 필터·같은 ChEMBL 버전을 사용해, 선택성 모델의 학습 입력을 만든다.

출력: input/chembl37_<target>_activities.json
"""

from __future__ import annotations

import concurrent.futures
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
OUT = HERE / "input"
BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
PAGE_SIZE = 1000
MAX_WORKERS = 3

TARGETS = {"dpp8": "CHEMBL4657", "dpp9": "CHEMBL4793"}

ONLY = ",".join([
    "activity_id", "molecule_chembl_id", "canonical_smiles",
    "standard_type", "standard_relation", "standard_value", "standard_units",
    "pchembl_value", "assay_chembl_id", "assay_type", "bao_endpoint",
    "data_validity_comment", "activity_comment", "document_chembl_id",
    "src_id", "standard_flag", "potential_duplicate", "target_chembl_id",
])


def fetch_json(resource: str, params: dict | None = None) -> dict:
    query = f"?{urlencode(params)}" if params else ""
    url = f"{BASE_URL}/{resource}{query}"
    last = None
    for attempt in range(4):
        try:
            req = Request(url, headers={"User-Agent": "DPP4-course-project/1.0"})
            with urlopen(req, timeout=120) as resp:
                return json.load(resp)
        except Exception as exc:  # noqa: BLE001
            last = exc
            if attempt < 3:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"ChEMBL 요청 실패: {url}") from last


def fetch_target(name: str, target_id: str, db_version: str) -> dict:
    query = {
        "target_chembl_id": target_id,
        "standard_type": "IC50",
        "standard_flag": "1",
        "potential_duplicate": "0",
        "order_by": "activity_id",
        "only": ONLY,
    }
    total = int(fetch_json("activity.json", {**query, "limit": "1", "offset": "0"})["page_meta"]["total_count"])
    offsets = list(range(0, total, PAGE_SIZE))

    def page(offset: int):
        data = fetch_json("activity.json", {**query, "limit": str(PAGE_SIZE), "offset": str(offset)})
        return offset, data.get("activities", [])

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        pages = sorted(pool.map(page, offsets), key=lambda it: it[0])
    rows = [a for _, p in pages for a in p]
    if len(rows) != total:
        raise RuntimeError(f"{name}: 예상 {total}건, 수신 {len(rows)}건")

    snapshot = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "chembl_db_version": db_version,
        "target_name": name,
        "target_chembl_id": target_id,
        "query": query,
        "record_count": len(rows),
        "activities": rows,
    }
    path = OUT / f"chembl37_{name}_activities.json"
    path.write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")
    print(f"{name} ({target_id}): {len(rows):,}건 -> {path.name}")
    return snapshot


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    status = fetch_json("status.json")
    version = status.get("chembl_db_version")
    if version != "ChEMBL_37":
        raise RuntimeError(f"ChEMBL_37을 기대했으나 {version!r}")
    print("ChEMBL 버전:", version)
    for name, tid in TARGETS.items():
        fetch_target(name, tid, version)


if __name__ == "__main__":
    main()
