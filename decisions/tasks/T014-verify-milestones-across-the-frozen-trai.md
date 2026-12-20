---
id: T014
title: Verify milestones across the frozen train and development tasks
status: active
date: 2026-12-20
implements: [D007, D012]
depends_on: [T003]
tests: ["tests/test_split_progress.py::TestSplitProgress::test_coverage", "tests/test_split_progress.py::TestSplitProgress::test_replay", "tests/test_split_progress.py::TestSplitProgress::test_partial", "tests/test_split_progress.py::TestSplitProgress::test_revocation"]
assignee: "Codex"
verified: {"T003": "7976f0e880", "D007": "3abb93997e", "D012": "c96b31e4e5"}
---

## Goal
Verify pickups and durable goals across all five train tasks and the development task using pinned symbolic state.

## Tests
- test_coverage matches the frozen tasks and excludes test tasks.
- test_replay checks committed pickup and placement credit against pinned examples.
- test_partial checks incomplete progress and the independent coffee machine flag.
- test_revocation checks persistent credit after reversal and restoration.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Read D007, D012 and T003. Test only train and development goals with committed events. (against T003@7976f0, D007@3abb93, D012@c96b31)
