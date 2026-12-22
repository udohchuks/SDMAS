---
id: T030
title: Add SFT dataset builder and masked LoRA trainer for D009
status: active
date: 2026-12-20
implements: [D001, D008, D009, D012]
depends_on: [T007, T029]
tests: ["tests/test_train_sft.py::TestTrainSft::test_build_dataset_dedup_and_sealed_guard", "tests/test_train_sft.py::TestTrainSft::test_adaptive_pass_draws_and_logs", "tests/test_train_sft.py::TestTrainSft::test_loss_mask_supervises_target_only", "tests/test_train_sft.py::TestTrainSft::test_empty_buffer_raises_bootstrap_error", "tests/test_train_sft.py::TestTrainSft::test_lora_config_matches_methodology"]
assignee: "Antigravity"
verified: {"T007": "0818b628d2", "T029": "f88b58380f", "D001": "4e99d0f178", "D008": "25a0751b12", "D009": "237d233b7a", "D012": "c96b31e4e5"}
---

## Goal
Add `train_sft.py` implementing `METHODOLOGY.md` sections 4 and 5: turn collected STaR episodes (`live_sim_trajectories.jsonl`, `board_log.json`, `star_log.json`, `sft_turns.jsonl`) into deduplicated verified units with uninflated first-attempt mastery, draw one buffer-sized 80/20 adaptive pass via `sampler.Sampler` (drawing dual-view units once), mask loss strictly to the target assistant reply tokens (`-100` on system, user, images, tool schemas, and error context), refuse sealed test tasks, stop with `BootstrapError` when no verified units exist, and train one shared LoRA adapter (`r=16, alpha=32, dropout=0.05, lr=1e-4`) on `Qwen/Qwen3.5-2B`.

## Tests
- `test_build_dataset_dedup_and_sealed_guard`: refuses sealed test tasks and deduplicates identical episode keys.
- `test_adaptive_pass_draws_and_logs`: draws one buffer-sized pass with `Sampler` (80% adaptive, 20% uniform) and logs draws and views per milestone.
- `test_loss_mask_supervises_target_only`: `build_labels()` sets `-100` on every prompt token and supervises only target tokens.
- `test_empty_buffer_raises_bootstrap_error`: raises `sampler.BootstrapError` when zero verified units survive.
- `test_lora_config_matches_methodology`: default LoRA hyperparameters match `METHODOLOGY.md` (`r=16, alpha=32, dropout=0.05, lr=1e-4`).

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Antigravity
- 2026-12-20 by Antigravity: Checked D001, D008, D009, D012, T007, T029 and METHODOLOGY sections 4-5. (against T007@0818b6, T029@f88b58, D001@4e99d0, D008@25a075, D009@237d23, D012@c96b31)
