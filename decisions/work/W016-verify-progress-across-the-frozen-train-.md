---
id: W016
title: Verify progress across the frozen train and development split
status: done
date: 2026-12-20
agent: Codex
closes: [T014]
files: ["progress.py", "extract.py", "tests/test_split_progress.py"]
depends_on: [W003, W005]
verified: {"W003": "25ee412b79", "W005": "ef701e7fe6", "T014": "90f7e4ca30"}
test_result: "4/4 pass (pytest)"
tested_fp: "43994d65ea"
---

## Work
progress.milestones tracks pickups, destinations and the coffee power flag. extract.record uses the surviving placement after a reversal.

## How it closes the tasks
T014 covers the five train tasks and development coffee against the pinned spec goals. Test tasks stay sealed.

## Open issues
Symbolic tests only. The original steak example repeats give_space and fails at step 6. The test replaces that duplicate with two communication ticks in memory. Coffee reaches its goal with resource conflicts, so milestone coverage does not certify a clean episode.

## Verification log

- 2026-12-20 by Codex: Checked T014 and W003/W005 against pinned goal conditions and partial, reversed and restored progress. (against W003@a084d5, W005@99a342, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W016 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W003@820495, W005@a053cd, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Split milestones unchanged; credit now needs a physical call that made the condition true (T023). Synthetic commits in tests name tool and before state. (against W003@5b0699, W005@603a63, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked progress.py/extract.py after T023/T027; split milestone tests updated for before/tool fields. (against W003@5b0699, W005@014480, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W003@5b0699, W005@ae4620, T014@90f7e4; tests 4/4 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W003@575564, W005@5ea404, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W003@3f0115, W005@106480, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W003@25ee41, W005@ef701e, T014@90f7e4; tests 4/4 pass (pytest))
