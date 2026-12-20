---
id: T001
title: Add a leaderless mode after native replay verification
status: active
date: 2026-12-20
implements: [D005]
depends_on: []
tests: ["tests/test_leaderless.py::TestLeaderless::test_native", "tests/test_leaderless.py::TestLeaderless::test_silent_start", "tests/test_leaderless.py::TestLeaderless::test_contention"]
verified: {"D005": "bdd9bd4601"}
assignee: "Codex"
---

## Goal
After D004 native replay and rejection checks, allow either robot to initiate work without a required planning exchange.

## Tests
- test_native preserves the original opening rules.
- test_silent_start checks both prompts and a legal first action for either agent.
- test_contention rejects simultaneous claims on an exclusive fixture.

## Done when
All tests pass and the work record documents the tested RoboTalk revision.

## Verification log

- 2026-12-20 by Codex: Checked D005 scope and D004 prerequisite. Tests cover both modes and resource exclusion. (against D005@bdd9bd)
- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Verified native symbolic replay W001 and D005. Implement only a local profile adapter, no changes to native simulator. (against D005@bdd9bd)
