---
id: T037
title: Compare the 2B and 4B models start by start
status: active
date: 2026-12-22
implements: [D028]
depends_on: [T035, T034]
tests: ["tests/test_compare_runs.py::TestCompareRuns::test_counts_finishes_refusals_and_real_plans", "tests/test_compare_runs.py::TestCompareRuns::test_starts_are_the_unit_of_the_sign_test", "tests/test_compare_runs.py::TestCompareRuns::test_a_run_with_a_failed_server_is_refused"]
verified: {"T035": "eb64236694", "T034": "a63edb739b", "D028": "35beef7b73"}
---

## Goal
Play D028's four runs and compare the models on the same starts.

## Tests
- counts: finishes, clean finishes, refused calls and plans that name real IDs are counted from the stored files.
- failed_server: a run with a server failure is refused, by the comparison and by the training gate.
- starts_are_the_unit: the sign test counts starts, because attempts from one start are not independent.

## Done when
The four runs are stored with a manifest and a summary, the run log has them, and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D028, T034 and T035. (against T035@928180, T034@a63edb, D028@a3ac4a)
- 2026-12-22 by Claude: Added the server failure test, found by the crash in this run. (against T035@928180, T034@a63edb, D028@a3ac4a)
- 2026-12-22 by Claude: Read against the D024 edit: a plan may list a move that is already done. Nothing here depends on that rule. (against T035@eb6423, T034@a63edb, D028@35beef)
