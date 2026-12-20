---
id: T010
title: Store and score benchmark runs
status: active
date: 2026-12-20
implements: [D013]
depends_on: []
tests: ["tests/test_bench.py::TestBench::test_scores", "tests/test_bench.py::TestBench::test_refuses_test_tasks", "tests/test_bench.py::TestBench::test_run_folder", "tests/test_bench.py::TestBench::test_manifest_fields", "tests/test_bench.py::TestBench::test_no_overwrite"]
assignee: "Claude (SDMAS session)"
verified: {"D013": "32b6e0a86c"}
---

## Goal
Store each benchmark run in its own folder and score RoboTalk's episode records, so every result links to its settings and cost.

## Tests
- test_scores: per task: episodes, error-free successes, final successes, mean goal fraction, rejected calls and messages, from RoboTalk's episode records.
- test_refuses_test_tasks: a run that contains any of the 3 sealed test tasks is refused.
- test_run_folder: a run is stored as benchmarks/<date>-<name>/ with manifest.json, trajectories.jsonl, scores.json and summary.md.
- test_manifest_fields: the manifest records the RoboTalk revision, model, backend, settings, tasks, pod, cost and times.
- test_no_overwrite: storing a run into an existing folder is refused.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D013: run folder layout, sealed test tasks, manifest with revision, settings and cost. (against D013@32b6e0)
