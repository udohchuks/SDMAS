---
id: T036
title: Drop wrong plans before training
status: active
date: 2026-12-22
implements: [D024]
depends_on: [T035, T034]
tests: ["tests/test_plan_check.py::TestPlanCheck::test_false_or_unknown_plans_are_wrong", "tests/test_plan_check.py::TestPlanCheck::test_first_step_must_fit_the_call", "tests/test_plan_check.py::TestPlanCheck::test_plan_must_not_take_what_the_partner_claimed", "tests/test_plan_check.py::TestPlanCheck::test_wrong_plan_drops_the_step_and_its_segment"]
verified: {"T035": "eb64236694", "T034": "a63edb739b", "D024": "b7646a39e9"}
---

## Goal
Build D024's filter: a step with a wrong plan is not a training target.

## Tests
- false_or_unknown: a missing plan, an unknown ID or an object placed on itself is wrong. A planned move that is already done is allowed.
- first_step: the first planned move must fit the call. Looking and talking fit any plan.
- partner_claimed: an object the partner claimed counts only after this robot has read the post.
- drops_the_step: only that step goes, and a segment goes when the step earned its milestone.

## Done when
The listed tests pass and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D024, T034 and T035. (against T035@928180, T034@a63edb, D024@961fee)
- 2026-12-22 by Claude: Goal and tests changed with D024: only an object on itself, an unknown ID, a claimed object or a misfit is wrong. (against T035@eb6423, T034@a63edb, D024@b7646a)
