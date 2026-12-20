---
id: T003
title: Trace a handoff to a verified outcome
status: active
date: 2026-12-20
implements: [D007]
depends_on: []
tests: ["tests/test_progress.py::TestProgress::test_handoff_credited", "tests/test_progress.py::TestProgress::test_missing_prerequisite_not_credited", "tests/test_progress.py::TestProgress::test_failed_action_not_credited", "tests/test_progress.py::TestProgress::test_historical_milestone_once", "tests/test_progress.py::TestProgress::test_persistent_condition_revoked"]
assignee: "Claude (SDMAS session)"
verified: {"D007": "3abb93997e"}
---

## Goal
Record each committed state change in a replay. Credit an enabling action by one robot only when removing it makes the other robot's later action fail. Track AddLemonToFish milestones: historical once, persistent by final state.

## Tests
- test_handoff_credited: agent_0 opening the fridge door is credited for agent_1's lemon pick-up.
- test_missing_prerequisite_not_credited: with the door kept closed, no handoff and no goal.
- test_failed_action_not_credited: a rejected call is never an enabler or outcome; the earlier handoff is still credited.
- test_historical_milestone_once: the lemon is held across several commits but "lemon retrieved" is credited once.
- test_persistent_condition_revoked: removing the lemon from the plate in the final state revokes "lemon on fish" (synthetic: no RoboTalk tool lifts it).

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D007: milestones historical once, persistent by final state, enablers from committed changes only. Tests named before code. (against D007@3abb93)
