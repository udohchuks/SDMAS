---
id: T032
title: Build the moved-start curriculum for stage 1
status: active
date: 2026-12-22
implements: [D020]
depends_on: [T031]
tests: ["tests/test_curriculum.py::TestCurriculum::test_every_start_replays_cleanly", "tests/test_curriculum.py::TestCurriculum::test_only_open_training_starts_are_written", "tests/test_curriculum.py::TestCurriculum::test_start_file_matches_the_replayed_state", "tests/test_curriculum.py::TestCurriculum::test_each_start_runs_n_times", "tests/test_curriculum.py::TestCurriculum::test_done_milestones_earn_no_credit_or_failure", "tests/test_curriculum.py::TestCurriculum::test_rejected_call_blocks_the_full_trajectory", "tests/test_curriculum.py::TestCurriculum::test_collections_merge", "tests/test_curriculum.py::TestCurriculum::test_stage_moves_at_12_and_below_4", "tests/test_curriculum.py::TestCurriculum::test_training_needs_a_finish_per_task", "tests/test_curriculum.py::TestCurriculum::test_evaluation_refuses_moved_starts", "tests/test_curriculum.py::TestCurriculum::test_replay_accepts_the_live_tool_list", "tests/test_curriculum.py::TestCurriculum::test_duplicate_keeps_the_clean_run"]
verified: {"T031": "cd8de8399d", "D020": "a309abb4a6"}
assignee: "Claude"
---

## Goal
Build D020 for stage 1: write each start as a scene, play it N times through star.py, keep only what D020 allows, and train on it. Stages 2 and later stay refused until D021 is accepted.

## Tests
- every_start, start_file_matches: all 98 setups replay with no error, and the scene file holds the resulting state.
- only_open_training: no held-out task, skipped start or stage above 1 is written.
- each_start_runs: every start is played N times in a row.
- done_milestones: a milestone already true at the start gives no credit, no training unit and no failure.
- rejected_call: a finish with a rejected call keeps segments, not the full trajectory.
- collections_merge: runs played side by side become one training set.
- stage_moves, training_needs: the 12 and 4 of 20 rules, and no training while a task has zero clean finishes.
- replay_accepts: a run that finished live also finishes in the replay.
- duplicate_keeps: a clean run is kept over a refused run with the same calls.
- evaluation_refuses: a moved start cannot enter a D011 comparison.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D020 and T031. (against T031@cd8de8, D020@a309ab)
- 2026-12-22 claimed by Claude
- 2026-12-22 by Claude: Added the replay test after round 1 showed the gap. (against T031@cd8de8, D020@a309ab)
- 2026-12-22 by Claude: Added the duplicate test found in the pre-commit review. (against T031@cd8de8, D020@a309ab)
