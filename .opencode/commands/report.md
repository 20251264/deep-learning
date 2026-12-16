---
description: Write the DPP-4 report with Solar Mini 4.5 (reasoning max)
model: upstage/solar-mini-4-5#max
---

Read `skill/report_instructions.md`, `skill/project_brief.md`, and the actual `experiment/` results before writing.

Before writing, verify the current execution settings with:
- `opencode api get /api/model/default`
- `opencode api get /api/session/{sessionID}/context/usage`

Record the actual model/provider/variant/reasoningEffort, context/output limits, current context window/compaction status, and how the model/variant was selected in the report. Use Solar Mini 4.5 (`upstage/solar-mini-4-5`) with variant `max` by default.

Follow the report instructions exactly. Do not fabricate experiments, results, or planned work. If inputs are missing or contradictory, include the "확인 사항" table and mark unresolved items "확인 필요".

Produce a DOCX or PDF in `report/` (max 20 pages, body 11pt). Report the saved path.
