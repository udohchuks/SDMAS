---
id: W033
title: Build the moved-start curriculum for stage 1
status: done
date: 2026-12-22
agent: Claude
closes: [T032]
files: ["curriculum.py", "splits/curriculum_starts.json", "star.py", "train_sft.py", "extract.py", "progress.py", "evaluate.py", "tests/test_curriculum.py", "benchmarks/2026-12-22-curriculum-r1/add_sugar_cubes/board_log.json", "benchmarks/2026-12-22-curriculum-r1/add_sugar_cubes/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r1/add_sugar_cubes/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r1/add_sugar_cubes/star_log.json", "benchmarks/2026-12-22-curriculum-r1/alcohol_serving_prep/board_log.json", "benchmarks/2026-12-22-curriculum-r1/alcohol_serving_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r1/alcohol_serving_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r1/alcohol_serving_prep/star_log.json", "benchmarks/2026-12-22-curriculum-r1/manifest.json", "benchmarks/2026-12-22-curriculum-r1/play.sh", "benchmarks/2026-12-22-curriculum-r1/r1-report.txt", "benchmarks/2026-12-22-curriculum-r1/serve.sh", "benchmarks/2026-12-22-curriculum-r1/smoke.log", "benchmarks/2026-12-22-curriculum-r1/veggie_dip_prep/board_log.json", "benchmarks/2026-12-22-curriculum-r1/veggie_dip_prep/live_sim_metrics.json", "benchmarks/2026-12-22-curriculum-r1/veggie_dip_prep/live_sim_trajectories.jsonl", "benchmarks/2026-12-22-curriculum-r1/veggie_dip_prep/star_log.json"]
depends_on: [W032]
verified: {"W032": "f8a59e5b94", "T032": "bb4b460400"}
test_result: "12/12 pass (pytest)"
tested_fp: "2be5d09853"
---

## Work
- `curriculum.py` replays each start's setup moves in the rules engine and writes the resulting scene. `report()`, `may_train()` and `next_stage()` hold the D020 counts. `usable()` refuses stage 2 and later until D021 is accepted.
- `splits/curriculum_starts.json` has the 98 starts without the search's `useful_calls`.
- `star.repeated_episodes()` and `--attempts` play each scene N times.
- `progress.done_at_start()` removes credit, and mastery failures, for milestones the start already meets.
- `extract.record(rejected=True)` keeps segments but not the full trajectory. `train_sft` passes it when any call was refused.
- `train_sft.load_collection()` accepts several run folders. `--merge-dir` saves merged weights for serving.
- `evaluate.from_live()` refuses moved starts.
- `progress._validator()` replays with the shared tool list and argument names, as live play does. The task list had lost 4 of 5 real finishes.
- `train_sft.build_dataset()` keeps the clean run when a refused run has the same executed calls.

## How it closes the tasks
- T032: the 12 named tests cover each rule. star.main() also ran all 112 stage 1 attempts through RoboTalk's own loop with a stand-in simulator and scripted replies. All 112 logs loaded, none skipped.

## Open issues
- Round 1 played 112 attempts and stopped at the gate (benchmarks/2026-12-22-curriculum-r1). One attempt still stops early in the replay at a give_space call.
- The prompt shows the start state, so a robot is told what it holds. Its history is empty.
- `--merge-dir` has no local test. It needs the real model.
- The D021 physical-round limit is not built.

## Verification log

- 2026-12-22 by Claude: Ran the 10 tests and all 112 stage 1 attempts with a stand-in simulator. (against W032@063f2f, T032@fd4ecb; tests 10/10 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W032@b48d59, T032@de2b27; tests 11/11 pass (pytest))
- 2026-12-22 by Claude: Read against the duplicate fix in train_sft.py. Only the choice between equal episodes changed. (against W032@086dbf, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Listed the stored benchmark files this work produced. No code changed. (against W032@293256, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W032@99de6c, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W032@0b1e7d, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W032@d18bb4, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W032@ecb968, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W032@406db2, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W032@0f0fe4, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W032@ee9a5c, T032@bb4b46; tests 12/12 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W032@f8a59e, T032@bb4b46; tests 12/12 pass (pytest))
