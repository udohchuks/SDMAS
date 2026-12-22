---
id: T034
title: Hint and resume failed attempts from the failure point
status: active
date: 2026-12-22
implements: [D023]
depends_on: [T032, T033]
tests: ["tests/test_resume.py::TestResume::test_failure_is_the_first_refused_call", "tests/test_resume.py::TestResume::test_failure_after_eight_calls_without_progress", "tests/test_resume.py::TestResume::test_hint_states_facts_and_never_a_move", "tests/test_resume.py::TestResume::test_resumed_run_replays_then_hints", "tests/test_resume.py::TestResume::test_hint_never_enters_the_training_prompt", "tests/test_resume.py::TestResume::test_plan_skips_finished_and_resumed_runs", "tests/test_resume.py::TestResume::test_only_whole_clean_joined_tries_train", "tests/test_resume.py::TestResume::test_gate_counts_hinted_finishes_and_stages_do_not", "tests/test_resume.py::TestResume::test_training_pictures_match_the_server", "tests/test_resume.py::TestResume::test_level_falls_at_12_and_rises_below_4"]
verified: {"T032": "bb4b460400", "T033": "ad8b4fe48b", "D023": "cadb02d113"}
---

## Goal
Build D023: find the failure point, replay the good calls, hint, let the model continue, and keep only joined attempts that pass from their own start.

## Tests
- failure (2): the first refused call or 8 calls with no new milestone, and the replay stops after the last credited milestone.
- hint_states_facts: each level gives only its facts, and the engine's advice is removed.
- resumed_run, hint_never_enters: replay first at no budget cost, then hints, and stored prompts stay plain.
- plan_skips, only_whole_clean: resume only plain failures, and train only on whole clean joined tries.
- training_pictures: training uses the server picture size.
- gate_counts, level_falls: hinted finishes open training, never stages or mastery. Detail falls at 12 of 20 and rises below 4.

## Done when
The listed tests pass, the loop runs with a stand-in simulator, and a work record closes this task.

## Verification log
- 2026-12-22 by Claude: Checked against D023, T032 and T033. (against T032@bb4b46, T033@ad8b4f, D023@cadb02)
- 2026-12-22 by Claude: Added the picture size test found by the GPU training test. (against T032@bb4b46, T033@ad8b4f, D023@cadb02)
