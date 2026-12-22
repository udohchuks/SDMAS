---
id: W009
title: Paired evaluation scorer
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T009]
files: ["evaluate.py", "tests/test_evaluate.py"]
depends_on: []
verified: {"T009": "97ac4ee0c0"}
test_result: "7/7 pass (pytest)"
tested_fp: "e145710574"
---

## Work
evaluate.compare checks identical scenes and settings, then reports per-task and overall rates, the paired change in percentage points, one-sided wins and the SFT-only label. evaluate.select_checkpoint refuses held-out scenes.

## How it closes the tasks
T009: all seven fixture tests pass.

## Open issues
Handoff, conflict, post, read and token counts are added when real runs produce them.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the task and its decision. Ran its tests. (against T009@97ac4e; tests 7/7 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): evaluate.py adds from_live and scene checks in select_checkpoint (T026). compare unchanged. (against T009@97ac4e; tests 7/7 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked evaluate.py after T026: added from_live() and matching/non-empty dev-scene checks. (against T009@97ac4e; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against T009@97ac4e; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against T009@97ac4e; tests 7/7 pass (pytest))
