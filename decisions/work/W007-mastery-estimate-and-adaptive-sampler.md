---
id: W007
title: Mastery estimate and adaptive sampler
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T007]
files: ["sampler.py", "tests/test_sampler.py"]
depends_on: [W005]
verified: {"W005": "ef701e7fe6", "T007": "0818b628d2"}
test_result: "7/7 pass (pytest)"
tested_fp: "12bf2bcbbc"
---

## Work
sampler.mastery gives smoothed per-milestone mastery and skips unreachable milestones. sampler.Sampler draws one unit per draw: 80% by 1 - p, 20% uniform, then one eligible view. Every draw is logged and seeded.

## How it closes the tasks
T007: the smoothing, the unreachable rule, the 80/20 mix, the 1 - p weighting, one unit per draw, the empty-buffer stop and the log all pass on fixtures.

## Open issues
Works on unit dicts with milestones and views. Turning W005 records into these units, and logging supervised tokens, is done when collection data exists.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the task and its decision. Ran its tests. (against W005@8d7e90, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-20 by Codex: Reviewed T007 and W005. The sampler unit format is unchanged. (against W005@99a342, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W007 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W005@a053cd, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Sampler code unchanged; upstream records now emit the id, milestones and views fields it reads. (against W005@603a63, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W005; sampler.py unchanged and now fed by extract.record() units. (against W005@014480, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W005@ae4620, T007@0818b6; tests 7/7 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W005@5ea404, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W005@106480, T007@0818b6; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W005@ef701e, T007@0818b6; tests 7/7 pass (pytest))
