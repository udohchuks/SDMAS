---
id: T026
title: Fix split seed, guards and evaluation inputs
status: active
date: 2026-12-20
implements: [D010, D011, D012]
depends_on: [T006, T008, T009]
tests: ["tests/test_split.py::TestSeed::test_seed_recorded", "tests/test_returns.py::TestGuards::test_bad_inputs_refused", "tests/test_evaluate.py::TestAuditFixes::test_selection_needs_matching_scenes", "tests/test_evaluate.py::TestAuditFixes::test_from_live"]
verified: {"T006": "fd5d0e46a1", "T008": "5a375b3896", "T009": "97ac4ee0c0", "D010": "269e0e5efb", "D011": "60073ea7ed", "D012": "c96b31e4e5"}
---

## Goal
Samuel: "work on all this fix", on the 20 Dec audit of SDMAS against D004 to D018. The split manifest records the seed it used. Return and loss functions refuse empty groups, zero budgets and progress outside 0 to 1. Checkpoint selection needs the same non-empty development scenes for every checkpoint. RoboTalk live records convert to evaluation results.

## Tests
- test_seed_recorded: freeze(seed=999) records 999; the default records SEED.
- test_bad_inputs_refused: empty groups, zero budget or horizon and progress outside 0 to 1 raise ValueError.
- test_selection_needs_matching_scenes: empty scores or different scenes across checkpoints raise EvaluationError.
- test_from_live: live records become (task, trajectory) results; a repeated scene raises.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the audit findings against the implemented decisions and the tasks it depends on. Tests named before the fix was committed. (against T006@fd5d0e, T008@5a375b, T009@97ac4e, D010@269e0e, D011@60073e, D012@c96b31)
