---
id: W030
title: Add D019 opening cue and clean SFT turn capture to star.py
status: done
date: 2026-12-20
agent: Antigravity
closes: [T029]
files: ["star.py", "tests/test_star.py", "benchmarks/2026-12-20-star-collect-16/board_log.json", "benchmarks/2026-12-20-star-collect-16/live_sim_metrics.json", "benchmarks/2026-12-20-star-collect-16/live_sim_trajectories.jsonl", "benchmarks/2026-12-20-star-collect-16/monitor.log", "benchmarks/2026-12-20-star-collect-16/sft_plan.json", "benchmarks/2026-12-20-star-collect-16/star_log.json"]
depends_on: [W029]
verified: {"W029": "4a05f7c04c", "T029": "f88b58380f"}
test_result: "3/3 pass (pytest)"
tested_fp: "2fbd57d0fd"
---

## Work
- Added `invited_opener()`, `opening_cue()`, `capture_record()`, and `build_sft_examples()` to `star.py`, plus `--d019-cue` and per-episode `captured_images/` copying + `sft_turns.jsonl` writing in `main()`.
- Added 3 tests in `tests/test_star.py::TestD019AndCapture`.

## How it closes the tasks
- `T029`: opening cue alternates across episodes on tick 0 only without assigning subtasks, clean captured turns exclude both the cue and STaR hints, and `build_sft_examples()` builds `prevention` and `recovery` examples with zero leaked hints or cues.

## Open issues
- Only `lemon_seasoning_fish` and `add_sugar_cubes` raw scenes are downloaded on pod `dozdkioa71f51m`, so the live 16-episode collection runs 8+8 across those two training tasks.

## Verification log

- 2026-12-20 by Antigravity: Verified D019 opening cue, clean capture, and build_sft_examples in star.py. (against W029@a0e1fc, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W029@ae78d1, T029@f88b58; tests 3/3 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W029@97c212, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W029@6615cb, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Listed the stored benchmark files this work produced. No code changed. (against W029@6615cb, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W029@6aded0, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W029@28b0c3, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W029@9f4878, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W029@ee16c2, T029@f88b58; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W029@4a05f7, T029@f88b58; tests 3/3 pass (pytest))
