---
id: W005
title: Joint episode record with per-agent loss masks
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T005]
files: ["extract.py", "tests/test_extract.py"]
depends_on: [W003]
verified: {"W003": "25ee412b79", "T005": "b6a4dacf88"}
test_result: "7/7 pass (pytest)"
tested_fp: "11a84446c1"
---

## Work
extract.record replays an episode once and stores its steps once, with verified units (complete, handoff, milestone) as tick ranges and per-agent target indices. extract.local_view, extract.example and extract.dedupe build each robot's masked view.

## How it closes the tasks
T005: a failed episode keeps the door-to-lemon handoff and the lemon placement, the rejected call is in no view or target, a clean success is one full unit, and records are identical across runs.

## Open issues
The bundled RoboTalk fixture breaks the release protocol at step 9, so it is not a complete success; the test names the key to get a clean one. Recovery and prevention views (hint-guided retries) are not built yet. Local views are symbolic: no images or tool results yet.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read T005, T003 and W003. Ran the seven extraction tests. (against W003@1f78c2, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-20 by Codex: Checked T005, W003 and use of surviving credit indices during extraction. (against W003@a084d5, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W005 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W003@820495, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): extract.py changed under T023: board-read views, unit ids and milestone lists, stricter clean prefix. T005 intent kept; tests updated for D006 reads. (against W003@5b0699, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked extract.py after T023/T027: board_reads() sorts same-tick posts like Board.commit(); _clean_prefix() rejects conflicts, protocol, and blocked; milestones kept on handoff overlap. (against W003@5b0699, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W003@5b0699, T005@b6a4da; tests 7/7 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W003@575564, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W003@3f0115, T005@b6a4da; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W003@25ee41, T005@b6a4da; tests 7/7 pass (pytest))
