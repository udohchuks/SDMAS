---
id: W017
title: Reuse recorded state for partial episode verification
status: done
date: 2026-12-20
agent: Codex
closes: [T015]
files: ["progress.py", "extract.py", "tests/test_reuse.py"]
depends_on: [W016]
verified: {"W016": "014b40ef45", "T015": "f98f6adb62"}
test_result: "3/3 pass (pytest)"
tested_fp: "1e7b357963"
---

## Work
extract.record uses progress.recorded_trail for both handoffs and milestones. Each counterfactual and prefix still gets an independent replay.

## How it closes the tasks
T015 compares canonical records from W016 for three fixtures. The partial fixture takes 9 validator runs instead of 11. A local median over five batches of five calls dropped from 74.6 to 62.1 ms per record.

## Open issues
This measures CPU extraction only. GPU savings are unmeasured.

## Verification log

- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W017 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W016@f4a005, T015@f98f6a; tests 3/3 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Shared replay kept. Record hashes re-baselined for the T023 record format; replay counts unchanged. (against W016@2800fa, T015@f98f6a; tests 3/3 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W016; single base replay preserved and test_reuse hashes re-baselined. (against W016@961157, T015@f98f6a; tests 3/3 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W016@29aa17, T015@f98f6a; tests 3/3 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W016@475381, T015@f98f6a; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W016@6f6e03, T015@f98f6a; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W016@014b40, T015@f98f6a; tests 3/3 pass (pytest))
