# sft-star-16

First end-to-end zero-teacher masked LoRA SFT bootstrap checkpoint trained from `star-collect-16` (`train_sft.py`, T030/W031; D001, D008, D009, D012, D019).

- **Pod:** `dozdkioa71f51m` (NVIDIA A40, `$0.59/h`), vLLM paused cleanly during training (`0 MiB` start VRAM).
- **Adapter on pod:** `/workspace/robotalk/outputs/sft-star-16/adapter` (`adapter_model.safetensors`, `43,675,104` bytes).
- **Environment:** `/workspace/vllm-sdmas/bin/python` (`transformers 5.25.1`, `torch 2.14.0+cu130`) + `/workspace/sdmas_train_pkgs` (`peft 0.22.0`, `accelerate 1.16.0`).
- **Config:** `Qwen/Qwen3.5-2B`, `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, `lr=1e-4`, `grad_accum=4`, `epochs=1`, `seed=20261220`, target-only `-100` loss masking.
- **Data:** `7` verified units (`3` first-attempt, `4` STaR-assisted; `6` milestone + `1` fixture-clearing `give_space` handoff with `milestones=[]`) -> `7` draws (80/20 adaptive/uniform via `sampler.Sampler`, `5` adaptive / `2` uniform) -> `7` supervised examples (`209` supervised tokens, `2` optimizer steps).
- **Losses:** `[1.1969, 1.1969, 1.3384, 1.5316, 0.4125, 0.3344, 0.3374]` (`mean_loss=0.9069`). Step 1 updated after example 4.
- **Compute:** `135.58s` wall time (including `mamba-ssm` kernel fetch), `peak_vram_mb=34516.1` (note: one soft allocator cache flush warning occurred on example 4; add gradient checkpointing + `use_cache=False` before larger/longer runs).
- **Balance:** `$8.8445` -> `$8.7951` prepaid.

## Honest scope note
This verifies the full zero-teacher STaR -> board sync -> causal verifier -> dual-view extraction -> 80/20 adaptive sampler -> target-masked multimodal LoRA SFT pipeline end-to-end on real GPU hardware. With only `7` single-turn examples (`2` optimizer steps, no task-object handoffs, `0` complete episodes), this checkpoint is a **bootstrap smoke step** and is not expected by itself to demonstrate multi-robot collaboration gains until more rounds (or a `D020` demo-seeded warm-start) provide richer handoff and completion trajectories.
