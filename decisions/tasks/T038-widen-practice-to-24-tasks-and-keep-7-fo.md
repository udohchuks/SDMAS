---
id: T038
title: Widen practice to 24 tasks and keep 7 for checking
status: active
date: 2026-12-22
implements: [D030, D025]
depends_on: [T032, T034]
tests: ["tests/test_practice.py::TestPractice::test_every_start_is_one_checked_move_from_the_goal", "tests/test_practice.py::TestPractice::test_each_task_has_a_mirrored_start", "tests/test_practice.py::TestPractice::test_check_tasks_are_never_practised_or_trained", "tests/test_practice.py::TestPractice::test_practice_tasks_are_official_training_tasks", "tests/test_practice.py::TestPractice::test_wide_set_is_written"]
verified: {"T032": "bb4b460400", "T034": "a63edb739b", "D030": "dd9bba607f", "D025": "317cc6b701"}
---

## Goal
Add D030's near-finish starts, a mirrored start for each, and the milestones the new tasks need. Keep the check tasks out of practice and training.

## Tests
- one_checked_move: each start is one move from its goal, that move earns a milestone, and the scene file does not hold it.
- mirrored_start: the two robots are swapped and nothing else changes.
- check_tasks: the seven check tasks are refused in practice and in training.
- official_training_tasks, wide_set: no development or sealed task is in, and 24 tasks with 56 starts are written.

## Done when
The listed tests pass, each kept start reaches its goal in the 3D simulator, and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D025, D030, T032 and T034. (against T032@bb4b46, T034@a63edb, D030@dd9bba, D025@317cc6)
