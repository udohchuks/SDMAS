---
id: W031
title: Add SFT dataset builder and masked LoRA trainer
status: done
date: 2026-12-20
agent: Antigravity
closes: [T030]
files: ["train_sft.py", "tests/test_train_sft.py", "benchmarks/2026-12-20-sft-star-16/adapter_config.json", "benchmarks/2026-12-20-sft-star-16/sft_plan.json", "benchmarks/2026-12-20-sft-star-16/training_log.json"]
depends_on: [W007, W030]
verified: {"W007": "8d57638439", "W030": "38ffd55562", "T030": "56daa51250"}
test_result: "5/5 pass (pytest)"
tested_fp: "1fdf32f2f1"
---

## Work
- Added `train_sft.py` with `check_tasks()`, `check_records()`, `build_dataset()`, `sample_pass()`, `build_labels()`, `load_collection()`, `_render_inputs()`, and `train_lora()` matching `METHODOLOGY.md` sections 4-5 (`r=16`, `lora_alpha=32`, `lora_dropout=0.05`, `lr=1e-4`, 80/20 adaptive/uniform mix, target-only loss masking, `BootstrapError` on empty buffer).
- `load_collection()` matches captured turns and STaR attempts by `(step_index, agent)` so concurrent thread completion order cannot misalign turns.
- Added `tests/test_train_sft.py` with 5 tests covering every `T030` requirement.

## How it closes the tasks
- `T030`: all 5 named tests pass locally.

## Open issues
- GPU execution of `train_lora()` awaits completion of the live 16-episode STaR collection on pod `dozdkioa71f51m` (using `/workspace/vllm-sdmas` with `transformers 5.25.1` plus `/workspace/sdmas_train_pkgs` holding `peft 0.22.0` and `accelerate 1.16.0`).

## Verification log

- 2026-12-20 by Antigravity: Verified train_sft.py and 5 unit tests against T030 and METHODOLOGY sections 4-5. (against W007@0df5eb, W030@0b7152, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W007@bdcc6c, W030@63fbdb, T030@56daa5; tests 5/5 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W007@2ae133, W030@9c6eaf, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W007@3c2d91, W030@9d7f56, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the duplicate fix in train_sft.py. Only the choice between equal episodes changed. (against W007@3c2d91, W030@9d7f56, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Listed the stored benchmark files this work produced. No code changed. (against W007@3c2d91, W030@dbc99f, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W007@3c2d91, W030@8c9fb6, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W007@3c2d91, W030@ddbc99, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W007@3c2d91, W030@b527a8, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W007@3c2d91, W030@d59f51, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W007@8d5763, W030@38ffd5, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W007@8d5763, W030@38ffd5, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W007@8d5763, W030@38ffd5, T030@56daa5; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W007@8d5763, W030@38ffd5, T030@56daa5; tests 5/5 pass (pytest))
