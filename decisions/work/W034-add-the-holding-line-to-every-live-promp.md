---
id: W034
title: Add the holding line to every live prompt
status: done
date: 2026-12-22
agent: Claude
closes: [T033]
files: ["claim.py", "star.py", "tests/test_holding.py", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/board_log.json", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r2/add_sugar_cubes/star_log.json", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/board_log.json", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r2/alcohol_serving_prep/star_log.json", "benchmarks/2026-12-22-curriculum-r2/manifest.json", "benchmarks/2026-12-22-curriculum-r2/play.sh", "benchmarks/2026-12-22-curriculum-r2/r2-report.txt", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/board_log.json", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r2/veggie_dip_prep/star_log.json"]
depends_on: [W023, W033]
verified: {"W023": "b8b92e8375", "W033": "50a6e11f4c", "T033": "ad8b4fe48b"}
test_result: "3/3 pass (pytest)"
tested_fp: "3293e2f882"
---

## Work
- `claim.holding_line()`, renamed `fact_lines()` in W036, writes the line from the rules engine's current state.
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
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W023@409dfd, W033@4e719b, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W023@b8b92e, W033@908047, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W023@b8b92e, W033@94f2a0, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W023@b8b92e, W033@7a8939, T033@ad8b4f; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W023@b8b92e, W033@50a6e1, T033@ad8b4f; tests 3/3 pass (pytest))
