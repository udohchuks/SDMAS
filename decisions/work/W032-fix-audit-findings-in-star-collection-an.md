---
id: W032
title: Fix audit findings in STaR collection and SFT data
status: done
date: 2026-12-21
agent: Claude
closes: [T031]
files: ["star.py", "train_sft.py", "extract.py", "claim.py", "liveboard.py", "tests/test_sft_fixes.py"]
depends_on: [W024, W028, W029, W030, W031]
verified: {"W024": "166b6f0d71", "W028": "13a83ac31c", "W029": "4a05f7c04c", "W030": "38ffd55562", "W031": "cca3d1838a", "T031": "cd8de8399d"}
test_result: "13/13 pass (pytest)"
tested_fp: "1f7afc8b1a"
---

## Work
- `train_sft.align_turns()` joins replies by each robot's own turn order. `match_episodes()` handles a scene that runs twice. Logs that disagree raise `AlignError` and the episode is listed in `stats["skipped"]`.
- `train_sft.target_message()` and `render_texts()` let the chat template write the tool call. Prompt text and tokens must be an exact prefix. Missing images stop the run.
- `star.collection_tasks()` requires `--tasks` and refuses `--resume`. `main()` refuses a used output folder. `train_sft.check_tasks()` refuses development tasks.
- `train_sft.executed_reads()` maps board reads through rejected turns.
- `star.reached_milestones()` finds milestones that had an opportunity. The rest give no mastery count.
- `claim.adapt()` drops the read hint when the tool is not offered. `star.attempt_request()` builds both the shown and the stored prompt.
- `star.paired_episodes()` and `scene_opener()` run each scene twice with swapped invitations.
- `extract._clean_prefix()` accepts a wait that the full run later releases.

## How it closes the tasks
- T031: the 13 named tests cover audit items 1 to 8. On the stored star-collect-16 logs, wrong replies went from 64 of 518 steps to 0, and all 16 episodes load with their reads.

## Open issues
- The trained adapter and its captured prompts were on a pod that no longer exists, so sft-star-16 cannot be rebuilt. Collect again before training.
- The stored-run check used spec start states, not the dataset's, so the two lemon units were not rebuilt.
- The tool-call form was checked with the Qwen3.5-4B tokenizer. Check the 2B processor with images before paid training.
- A decision to read the board is still not a training example.
- Four stored runs have no manifest (D013).

## Verification log

- 2026-12-21 by Claude: Ran the 13 tests, replayed both stored STaR runs and drove star.main() with a scripted model. (against W024@1fb975, W028@583e92, W029@ae78d1, W030@63fbdb, W031@b4c3e0, T031@cd8de8; tests 13/13 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W024@e4187d, W028@107163, W029@97c212, W030@9c6eaf, W031@8fb71a, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W024@c26bb1, W028@a6f25c, W029@6615cb, W030@9d7f56, W031@2e78ca, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the duplicate fix in train_sft.py. Only the choice between equal episodes changed. (against W024@c26bb1, W028@a6f25c, W029@6615cb, W030@9d7f56, W031@4f7915, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Listed the stored benchmark files this work produced. No code changed. (against W024@c26bb1, W028@a6f25c, W029@6615cb, W030@dbc99f, W031@158f47, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W024@5760af, W028@c44ac9, W029@6aded0, W030@8c9fb6, W031@edadc8, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W024@5760af, W028@c44ac9, W029@28b0c3, W030@ddbc99, W031@b28534, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W024@d6ff01, W028@a3b356, W029@9f4878, W030@b527a8, W031@038a14, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W024@d78080, W028@353e93, W029@ee16c2, W030@d59f51, W031@4aae60, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W024@166b6f, W028@13a83a, W029@4a05f7, W030@38ffd5, W031@b3ea5f, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W024@166b6f, W028@13a83a, W029@4a05f7, W030@38ffd5, W031@eed8d0, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W024@166b6f, W028@13a83a, W029@4a05f7, W030@38ffd5, W031@4b6bad, T031@cd8de8; tests 13/13 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W024@166b6f, W028@13a83a, W029@4a05f7, W030@38ffd5, W031@cca3d1, T031@cd8de8; tests 13/13 pass (pytest))
