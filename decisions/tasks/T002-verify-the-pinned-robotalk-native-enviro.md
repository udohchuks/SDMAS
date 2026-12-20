---
id: T002
title: Verify the pinned RoboTalk native environment
status: active
date: 2026-12-20
implements: [D004]
depends_on: []
tests: ["tests/test_native.py::TestNative::test_replay", "tests/test_native.py::TestNative::test_rejection"]
assignee: "Codex"
verified: {"D004": "478e9f7247"}
---

## Goal
Verify native symbolic replay of the bundled two-robot fixture at f853248 before changing coordination. Linux rendering and GPU checks remain separate.

## Tests
test_replay requires goal completion. test_rejection requires a specific invalid action to be rejected.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: D004 native symbolic baseline only. No simulator modifications. (against D004@478e9f)
