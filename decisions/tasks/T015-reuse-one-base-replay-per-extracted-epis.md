---
id: T015
title: Reuse one base replay per extracted episode
status: active
date: 2026-12-20
implements: [D007, D008]
depends_on: [T005, T014]
tests: ["tests/test_reuse.py::TestReuse::test_single_base", "tests/test_reuse.py::TestReuse::test_same_targets", "tests/test_reuse.py::TestReuse::test_clean"]
assignee: "Codex"
verified: {"T005": "b6a4dacf88", "T014": "90f7e4ca30", "D007": "3abb93997e", "D008": "25a0751b12"}
---

## Goal
Reuse recorded commits inside one extraction. Preserve independent counterfactuals and clean-prefix checks.

## Tests
- test_single_base counts only one full original replay for a partial episode.
- test_same_targets compares records with the pre-optimization fixture digests.
- test_clean checks one replay and no counterfactuals on clean success.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Reviewed T005, T014, D007, D008. Only reuse identical base state within the same extraction. (against T005@b6a4da, T014@90f7e4, D007@3abb93, D008@25a075)
