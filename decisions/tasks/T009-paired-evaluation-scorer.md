---
id: T009
title: Paired evaluation scorer
status: active
date: 2026-12-20
implements: [D011]
depends_on: []
tests: ["tests/test_evaluate.py::TestEvaluate::test_requires_identical_scenes", "tests/test_evaluate.py::TestEvaluate::test_requires_identical_settings", "tests/test_evaluate.py::TestEvaluate::test_error_free_only", "tests/test_evaluate.py::TestEvaluate::test_paired_change", "tests/test_evaluate.py::TestEvaluate::test_solved_by_one", "tests/test_evaluate.py::TestEvaluate::test_sft_only_label", "tests/test_evaluate.py::TestEvaluate::test_selection_refuses_test_scenes"]
assignee: "Claude (SDMAS session)"
verified: {"D011": "60073ea7ed"}
---

## Goal
Score prompted and trained teams on identical held-out scenes and settings, and keep test outcomes out of checkpoint selection.

## Tests
- test_requires_identical_scenes: prompted and trained results must cover the same scenes.
- test_requires_identical_settings: budgets, board rules, temperature and seeds must match.
- test_error_free_only: a completed job with a rejected call is not a success.
- test_paired_change: per-task rates and the paired percentage-point change are right.
- test_solved_by_one: scenes solved by only one condition are listed.
- test_sft_only_label: a checkpoint without RL is labelled SFT-only.
- test_selection_refuses_test_scenes: checkpoint selection refuses any held-out scene.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D011 and METHODOLOGY section 6: paired scenes, error-free success, SFT-only label, no test use in selection. (against D011@60073e)
