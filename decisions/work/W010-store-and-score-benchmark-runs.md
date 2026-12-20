---
id: W010
title: Store and score benchmark runs
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T010]
files: ["bench.py", "tests/test_bench.py"]
depends_on: [W006]
verified: {"W006": "5601b19169", "T010": "6817bc2aa5"}
test_result: "5/5 pass (pytest)"
tested_fp: "4393c7e358"
---

## Work
bench.score counts episodes, error-free and final successes, goal fraction, rejected calls and messages per task from RoboTalk's live_sim_trajectories.jsonl records. bench.store writes benchmarks/<date>-<name>/ with manifest.json, trajectories.jsonl, scores.json and summary.md, and never overwrites.

## How it closes the tasks
T010: all five tests pass; the sealed test tasks from splits/sdmas_5_1_3.json are refused.

## Open issues
Handoff credit (progress.py) on live episodes needs the full step records; added once a live run returns them.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read T010, D013 and W006. Ran the five bench tests. (against W006@c0a4fd, T010@6817bc; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): bench.py unchanged; upstream evaluation change does not alter its scoring. (against W006@5601b1, T010@6817bc; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W006; bench.py unchanged. (against W006@5601b1, T010@6817bc; tests 5/5 pass (pytest))
