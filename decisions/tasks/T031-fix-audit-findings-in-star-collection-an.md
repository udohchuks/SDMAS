---
id: T031
title: Fix audit findings in STaR collection and SFT data
status: active
date: 2026-12-21
implements: [D006, D008, D009, D012, D019]
depends_on: [T028, T029, T030]
tests: ["tests/test_sft_fixes.py::TestSftFixes::test_turns_join_by_robot_order", "tests/test_sft_fixes.py::TestSftFixes::test_misaligned_turns_are_refused", "tests/test_sft_fixes.py::TestSftFixes::test_board_reads_survive_rejected_calls", "tests/test_sft_fixes.py::TestSftFixes::test_paired_episodes_match_their_own_turns", "tests/test_sft_fixes.py::TestSftFixes::test_target_uses_native_tool_call", "tests/test_sft_fixes.py::TestSftFixes::test_prompt_must_prefix_target", "tests/test_sft_fixes.py::TestSftFixes::test_collection_requires_named_training_tasks", "tests/test_sft_fixes.py::TestSftFixes::test_sft_refuses_development_task", "tests/test_sft_fixes.py::TestSftFixes::test_unreachable_milestone_not_a_failure", "tests/test_sft_fixes.py::TestSftFixes::test_read_hint_only_with_read_tool", "tests/test_sft_fixes.py::TestSftFixes::test_captured_prompt_matches_model_prompt", "tests/test_sft_fixes.py::TestSftFixes::test_paired_scenes_swap_opener", "tests/test_sft_fixes.py::TestSftFixes::test_prefix_keeps_wait_released_later"]
assignee: "Claude"
verified: {"T028": "64331b7ba4", "T029": "f88b58380f", "T030": "56daa51250", "D006": "fa1987b756", "D008": "25a0751b12", "D009": "237d233b7a", "D012": "c96b31e4e5", "D019": "5a19ed9418"}
---

## Goal
Fix audit findings 1 to 8 (2026-12-21) so every training example pairs a verified step with the reply that produced it, in the tool-call format the model is served with, and collection follows D012 and D019. Samuel: "fix the issues".

## Tests
- turns_join, misaligned, paired_episodes: replies join by each robot's own turn order. A count or tool mismatch is reported, never guessed.
- board_reads_survive: a rejected call no longer drops the episode's reads.
- target_uses_native, prompt_must_prefix: targets use the chat template's own tool-call form.
- collection_requires, sft_refuses: no run without named training tasks; no development task in SFT.
- unreachable_milestone: a milestone whose prerequisite never held gives no mastery count (D009).
- read_hint, captured_prompt: a prompt offers read_messages only with the tool, and the stored prompt is the one the model saw without the cue.
- paired_scenes: each scene runs twice with the invitation swapped and a seeded first robot (D019).
- prefix_keeps_wait: a wait released later in the run does not reject an earlier good step.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-21 claimed by Claude
- 2026-12-21 by Claude: Checked against D006, D008, D009, D012, D019, T028 to T030 and METHODOLOGY sections 3 and 4. (against T028@64331b, T029@f88b58, T030@56daa5, D006@fa1987, D008@25a075, D009@237d23, D012@c96b31, D019@5a19ed)
