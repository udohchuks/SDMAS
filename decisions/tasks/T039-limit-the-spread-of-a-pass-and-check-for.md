---
id: T039
title: Limit the spread of a pass and check for memorising after a round
status: active
date: 2026-12-22
implements: [D025, D031]
depends_on: [T031, T037, T038]
tests: ["tests/test_memorising.py::TestMemorising::test_a_wide_pass_has_no_problems", "tests/test_memorising.py::TestMemorising::test_trim_limits_repeats_and_task_share", "tests/test_memorising.py::TestMemorising::test_three_tasks_or_few_prompts_are_refused", "tests/test_memorising.py::TestMemorising::test_only_practice_gains_means_memorising", "tests/test_memorising.py::TestMemorising::test_the_check_kitchen_cannot_enter_training", "tests/test_memorising.py::TestMemorising::test_the_pass_carries_task_names", "tests/test_memorising.py::TestMemorising::test_the_fit_test_takes_the_largest_prompts"]
verified: {"T031": "cd8de8399d", "T037": "b22c3dd220", "T038": "29b0ce5ffc", "D025": "317cc6b701", "D031": "001585fd41"}
---

## Goal
Print and enforce the D025 limits before training, compare both models on three groups after it, and measure whether 4B training fits the GPU without keeping weights.

## Tests
- a_wide_pass_has_no_problems: 12 tasks with 12 prompts each pass.
- trim_limits_repeats_and_task_share: repeats over 3 and a task over 10 percent are cut, other tasks stay.
- three_tasks_or_few_prompts_are_refused: too few tasks, too few prompts and an empty pass are reported.
- only_practice_gains_means_memorising: only a gain that stays in the practised starts gives the warning. Unequal runs are refused.
- the_check_kitchen_cannot_enter_training: a run from another kitchen layout is refused.
- the_pass_carries_task_names: each example knows its task.
- the_fit_test_takes_the_largest_prompts: the memory test uses the worst case.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D025's limits and groups. (against T031@cd8de8, T037@88f8ac, T038@29b0ce, D025@317cc6, D031@9dd10e)
- 2026-12-22 by Claude: Read against the D024 edit: a plan may list a move that is already done. Nothing here depends on that rule. (against T031@cd8de8, T037@b22c3d, T038@29b0ce, D025@317cc6, D031@001585)
