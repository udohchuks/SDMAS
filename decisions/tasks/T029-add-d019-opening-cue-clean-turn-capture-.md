---
id: T029
title: Add D019 opening cue, clean turn capture, and cohort manifest for 16-episode STaR collection
status: active
date: 2026-12-20
implements: [D006, D008, D009, D012, D018, D019]
depends_on: [T028]
tests: ["tests/test_star.py::TestD019AndCapture::test_opening_cue_alternates_and_only_tick_zero", "tests/test_star.py::TestD019AndCapture::test_cue_excluded_from_clean_capture", "tests/test_star.py::TestD019AndCapture::test_build_sft_examples_masks_and_no_leak"]
assignee: "Antigravity"
verified: {"T028": "64331b7ba4", "D006": "fa1987b756", "D008": "25a0751b12", "D009": "237d233b7a", "D012": "c96b31e4e5", "D018": "255a3f7bdd", "D019": "5a19ed9418"}
---

## Goal
Add `D019`'s collection-only counterbalanced opening invitation (one turn on tick 0, alternating across paired episodes, never assigning a subtask, excluded from training inputs) and clean per-turn multimodal capture (`sft_turns.jsonl`: exact clean prompt, `image_paths`, `tool_schemas`, target reply, and `assisted`/`hint_used` metadata) to `star.py`, plus a pure helper `build_sft_examples()` that turns verified units + captured turns into masked `(messages, image_paths, target_text, view)` examples with zero leaked cues or hints.

## Tests
- `test_opening_cue_alternates_and_only_tick_zero`: `invited_opener()` alternates between `agent_0` and `agent_1` across consecutive episodes, and `opening_cue()` returns text only for the invited robot on tick 0 with no assigned subtask or scripted message.
- `test_cue_excluded_from_clean_capture`: `capture_record()` stores the clean prompt without the `D019` cue or STaR hint text.
- `test_build_sft_examples_masks_and_no_leak`: `build_sft_examples()` emits `prevention` (clean, no error, no hint, no cue) and `recovery` (ordinary error as masked user context, no hint, no cue) training examples from verified units.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Antigravity
- 2026-12-20 by Antigravity: Checked accepted D019 (counterbalanced one-turn opening cue excluded from training inputs) plus D006, D008, D009, D012, D018 and T028. (against T028@64331b, D006@fa1987, D008@25a075, D009@237d23, D012@c96b31, D018@255a3f, D019@5a19ed)
