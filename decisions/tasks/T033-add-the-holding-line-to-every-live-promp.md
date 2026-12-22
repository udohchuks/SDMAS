---
id: T033
title: Add the holding line to every live prompt
status: active
date: 2026-12-22
implements: [D022]
depends_on: [T022, T032]
tests: ["tests/test_holding.py::TestHolding::test_every_live_prompt_says_what_each_robot_holds", "tests/test_holding.py::TestHolding::test_line_follows_the_current_state", "tests/test_holding.py::TestHolding::test_line_is_in_the_stored_training_prompt"]
verified: {"T022": "3cbc53d901", "T032": "bb4b460400", "D022": "13f9083c9c"}
---

## Goal
Add the D022 line to claim.py and star.py from the rules engine's current state.

## Tests
- every_live_prompt: claim.py's own runs, used for evaluation, show the line.
- line_follows: the line changes when an object is picked up or placed, and names no action.
- line_is_in_the_stored: star.py stores the prompt with the line, so SFT trains on it.

## Done when
The listed tests pass and a work record closes this task.

## Verification log
- 2026-12-22 by Claude: Checked against D022, T022 and T032. (against T022@3cbc53, T032@bb4b46, D022@13f908)
