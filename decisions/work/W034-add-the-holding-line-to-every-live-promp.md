---
id: W034
title: Add the holding line to every live prompt
status: done
date: 2026-12-22
agent: Claude
closes: [T033]
files: ["claim.py", "star.py", "tests/test_holding.py", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/board_log.json", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/star_log.json", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/board_log.json", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/star_log.json", "benchmarks/2026-12-22-curriculum-r2/manifest.json", "benchmarks/2026-12-22-curriculum-r2/play.sh", "benchmarks/2026-12-22-curriculum-r2/r2-report.txt", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/board_log.json", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/star_log.json"]
depends_on: [W023, W033]
verified: {"W023": "ad1805f3f5", "W033": "5d5ff544d0", "T033": "ad8b4fe48b"}
test_result: "3/3 pass (pytest)"
tested_fp: "dd400be3ee"
---

## Work
- `claim.holding_line()` writes the line from the rules engine's current state.
- `claim.main()`, used for evaluation, and `star.main()` both pass it to `claim.adapt()`.
- It is part of attempt 0's prompt, so the stored training prompt has it too.

## How it closes the tasks
- T033: the tests run both main functions with a scripted model and read every prompt sent.

## Open issues
- Earlier runs had no such line. Compare only runs that share the same prompt.

## Verification log

- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W023@f435b1, W033@aff1a8, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Stored the round 2 results. No code changed. (against W023@f435b1, W033@aff1a8, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W023@f435b1, W033@e42a2d, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W023@ad1805, W033@5d5ff5, T033@ad8b4f; tests 3/3 pass (pytest))
