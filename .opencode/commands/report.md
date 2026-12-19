---
description: Write the DPP-4 report with Solar Mini 4.5 (reasoning max)
model: upstage/solar-mini-4-5#max
---

Read `skill/SKILL.md` as the only instruction document. It contains the project brief, report rules, and exact paths to the few result tables and figures needed. Do not read other skill documents or scan scripts, raw outputs, or logs.

Before writing, verify the current execution settings with:
- `opencode api get /api/model/default`
- `opencode api get /api/session/{sessionID}/context/usage`

Record the actual model/provider/variant/reasoningEffort, context/output limits, current context window/compaction status, and how the model/variant was selected in the report. Use Solar Mini 4.5 (`upstage/solar-mini-4-5`) with variant `max` by default.

Follow `skill/SKILL.md` exactly. Do not fabricate experiments, results, or planned work. If a listed result is missing or contradictory, mark only the affected statement "확인 필요" and identify its source.

Produce exactly one final DOCX in `report/` (max 20 pages, body 11pt). Keep no README, prompt, PDF copy, or intermediate report in that folder. Report the saved path and page count.
