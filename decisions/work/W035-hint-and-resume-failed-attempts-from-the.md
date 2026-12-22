---
id: W035
title: Hint and resume failed attempts from the failure point
status: done
date: 2026-12-22
agent: Claude
closes: [T034]
files: ["resume.py", "star.py", "train_sft.py", "curriculum.py", "tests/test_resume.py", "serve.py", "benchmarks/2026-12-22-curriculum-h1/h1a-add_sugar_cubes/board_log.json", "benchmarks/2026-12-22-curriculum-h1/h1a-add_sugar_cubes/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-h1/h1a-add_sugar_cubes/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-h1/h1a-add_sugar_cubes/resume_plan.json", "benchmarks/2026-12-22-curriculum-h1/h1a-add_sugar_cubes/star_log.json", "benchmarks/2026-12-22-curriculum-h1/h1a-alcohol_serving_prep/board_log.json", "benchmarks/2026-12-22-curriculum-h1/h1a-alcohol_serving_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-h1/h1a-alcohol_serving_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-h1/h1a-alcohol_serving_prep/resume_plan.json", "benchmarks/2026-12-22-curriculum-h1/h1a-alcohol_serving_prep/star_log.json", "benchmarks/2026-12-22-curriculum-h1/h1a-report.txt", "benchmarks/2026-12-22-curriculum-h1/h1a-veggie_dip_prep/board_log.json", "benchmarks/2026-12-22-curriculum-h1/h1a-veggie_dip_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-h1/h1a-veggie_dip_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-h1/h1a-veggie_dip_prep/resume_plan.json", "benchmarks/2026-12-22-curriculum-h1/h1a-veggie_dip_prep/star_log.json", "benchmarks/2026-12-22-curriculum-h1/h1b-add_sugar_cubes/board_log.json", "benchmarks/2026-12-22-curriculum-h1/h1b-add_sugar_cubes/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-h1/h1b-add_sugar_cubes/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-h1/h1b-add_sugar_cubes/resume_plan.json", "benchmarks/2026-12-22-curriculum-h1/h1b-add_sugar_cubes/star_log.json", "benchmarks/2026-12-22-curriculum-h1/h1b-alcohol_serving_prep/board_log.json", "benchmarks/2026-12-22-curriculum-h1/h1b-alcohol_serving_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-h1/h1b-alcohol_serving_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-h1/h1b-alcohol_serving_prep/resume_plan.json", "benchmarks/2026-12-22-curriculum-h1/h1b-alcohol_serving_prep/star_log.json", "benchmarks/2026-12-22-curriculum-h1/h1b-report.txt", "benchmarks/2026-12-22-curriculum-h1/h1b-veggie_dip_prep/board_log.json", "benchmarks/2026-12-22-curriculum-h1/h1b-veggie_dip_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-h1/h1b-veggie_dip_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-h1/h1b-veggie_dip_prep/resume_plan.json", "benchmarks/2026-12-22-curriculum-h1/h1b-veggie_dip_prep/star_log.json", "benchmarks/2026-12-22-curriculum-h1/hint.sh", "benchmarks/2026-12-22-curriculum-h1/manifest.json", "benchmarks/2026-12-22-curriculum-h1/train.sh", "benchmarks/2026-12-22-curriculum-h1/training-test-log.json"]
depends_on: [W033, W034]
verified: {"W033": "50a6e11f4c", "W034": "5ec0b1343f", "T034": "a63edb739b"}
test_result: "10/10 pass (pytest)"
tested_fp: "d0fc637204"
---

## Work
- `resume.py` finds the failure point, writes the plan of tries, fills in the hint from the rules engine's state, and moves the hint level.
- `star.py --resume-plan` replays the stored replies, board reads included, then asks the model with the hint. Stored prompts leave the hint out.
- `train_sft` keeps a hinted try only as a whole clean finish and leaves it out of mastery.
- `train_sft.py` finds RoboTalk by itself and reads pictures at the server size, both found by the GPU training test.
- `curriculum.py report` counts plain and hinted runs apart. Both can open training.

## How it closes the tasks
- T034: 10 tests, one or more for each rule. The full loop also ran through RoboTalk's own code with a stand-in simulator, including a resume after a pick-up.

## Open issues
- With refused calls removed, the two robots' replayed calls can interleave differently. The joined attempt is checked by the rules, so a bad one is dropped.
- D024's plan line is not built.

## Verification log

- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W033@e42a2d, W034@a39136, T034@4b98c1; tests 9/9 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W033@5d5ff5, W034@fdbdf5, T034@a63edb; tests 10/10 pass (pytest))
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W033@4e719b, W034@63a24c, T034@a63edb; tests 10/10 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W033@908047, W034@e21d0d, T034@a63edb; tests 10/10 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W033@94f2a0, W034@046ceb, T034@a63edb; tests 10/10 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W033@7a8939, W034@9dec75, T034@a63edb; tests 10/10 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W033@50a6e1, W034@5ec0b1, T034@a63edb; tests 10/10 pass (pytest))
