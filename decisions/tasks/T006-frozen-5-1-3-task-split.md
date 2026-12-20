---
id: T006
title: Frozen 5-1-3 task split
status: active
date: 2026-12-20
implements: [D012]
depends_on: []
tests: ["tests/test_split.py::TestSplit::test_isolation", "tests/test_split.py::TestSplit::test_phases", "tests/test_split.py::TestSplit::test_length_counts_physical_steps", "tests/test_split.py::TestSplit::test_frozen_manifest"]
assignee: "Claude (SDMAS session)"
verified: {"D012": "c96b31e4e5"}
---

## Goal
Rank all 53 tasks by the physical-step length of the example solution in the pinned RoboTalk task specs. Cut each official list into thirds and draw the 5/1/3 split with seed 20261220. Save it as splits/sdmas_5_1_3.json.

## Tests
- test_isolation: train, development and test sets share no task; train and development come from the official training list, test from the held-out list.
- test_phases: 2 easy, 2 intermediate and 1 hard training task, and one test task from each held-out third.
- test_length_counts_physical_steps: solution length counts physical skills only, not images, messages or waits.
- test_frozen_manifest: the saved manifest equals a fresh draw with the same seed and records the RoboTalk revision.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D012. Uses the example solution in the pinned code's task specs (same measure as the dataset, no download). (against D012@c96b31)
