---
id: T016
title: Archive paired leaderless tool-call benchmarks
status: active
date: 2026-12-20
implements: [D013, D016]
depends_on: [T010, T013]
tests: ["tests/test_paired_runs.py::TestPairedRuns::test_paired_scenes", "tests/test_paired_runs.py::TestPairedRuns::test_scores", "tests/test_paired_runs.py::TestPairedRuns::test_tool_counts"]
assignee: "Codex"
verified: {"T010": "6817bc2aa5", "T013": "2d2a19ffb8", "D013": "32b6e0a86c", "D016": "ba5d76b9c3"}
---

## Goal
Save paired live leaderless runs with and without the agreement rule. Preserve the evidence behind tool quality scores and keep test tasks sealed.

## Tests
- test_paired_scenes compares task and trajectory IDs across conditions and checks the frozen split.
- test_scores recomputes scores from the stored episodes.
- test_tool_counts reproduces tool metrics from step records.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Reviewed D013, D016, T010 and T013. Both prompts use the same intermediate mode and paired train and dev scenes. (against T010@6817bc, T013@2d2a19, D013@32b6e0, D016@ba5d76)
