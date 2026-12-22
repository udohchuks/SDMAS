---
id: T040
title: Turn a wrong place result into an example for the goal it reached
status: active
date: 2026-12-22
implements: [D029, D025]
depends_on: [T036, T039]
tests: ["tests/test_hindsight.py::TestHindsight::test_a_wrong_place_becomes_the_goal", "tests/test_hindsight.py::TestHindsight::test_a_goal_move_or_a_finished_attempt_gives_none", "tests/test_hindsight.py::TestHindsight::test_a_robot_that_talked_gives_none", "tests/test_hindsight.py::TestHindsight::test_putting_an_object_back_gives_none", "tests/test_hindsight.py::TestHindsight::test_a_plan_for_another_place_gives_none", "tests/test_hindsight.py::TestHindsight::test_at_most_half_of_a_round"]
verified: {"T036": "6d5a42bc5f", "T039": "946f6ccb78", "D029": "42c93389ce", "D025": "317cc6b701"}
---

## Goal
Build D029 for placements. Pick-ups and doors are left out, so they can never outnumber placements.

## Tests
- a_wrong_place_becomes_the_goal: only the task text changes, and the target is the robot's own call.
- a_goal_move_or_a_finished_attempt_gives_none: real goal moves stay normal examples.
- a_robot_that_talked_gives_none: a message sent or read before the move drops it. The other robot's do not.
- putting_an_object_back_gives_none: the new goal must be false at the attempt's start too.
- a_plan_for_another_place_gives_none: a plan that disagrees with the new goal would teach a contradiction.
- at_most_half_of_a_round: hindsight examples never outnumber the others, and the D025 limits still hold.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D029 and the D025 limits. (against T036@6d5a42, T039@946f6c, D029@42c933, D025@317cc6)
- 2026-12-22 by Claude: Added the plan test after reading the 18 stored examples. (against T036@6d5a42, T039@946f6c, D029@42c933, D025@317cc6)
