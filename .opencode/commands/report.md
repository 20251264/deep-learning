---
description: Write the DPP-4 report with Solar Mini 4.5 (reasoning max)
model: upstage/solar-mini-4-5#max
---

Read `report/README.md` first, then read only the listed files and result tables. Do not scan every script, raw output, or log under `experiment/` unless the listed sources leave a specific fact unresolved.

Before writing, verify the current execution settings with:
- `opencode api get /api/model/default`
- `opencode api get /api/session/{sessionID}/context/usage`

Record the actual model/provider/variant/reasoningEffort, context/output limits, current context window/compaction status, and how the model/variant was selected in the report. Use Solar Mini 4.5 (`upstage/solar-mini-4-5`) with variant `max` by default.

Follow the report instructions exactly. Do not fabricate experiments, results, or planned work. If inputs are missing or contradictory, mark only the affected statement "확인 필요" and identify its source.

Produce a new DOCX or PDF in `report/` (max 20 pages, body 11pt). Do not overwrite an existing report. Report the saved path and page count.
