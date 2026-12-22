---
id: W039
title: Widen practice to 24 tasks and keep 7 for checking
status: done
date: 2026-12-22
agent: Claude
closes: [T038]
files: ["splits/practice_starts.json", "curriculum.py", "progress.py", "resume.py", "star.py", "train_sft.py", "tests/test_practice.py", "tests/test_sft_fixes.py"]
depends_on: [W037]
verified: {"W037": "ae73b24905", "T038": "29b0ce5ffc"}
test_result: "5/5 pass (pytest)"
tested_fp: "e85211e3f2"
---

## Work
- `splits/practice_starts.json`: 52 starts for 26 tasks, plain and mirrored. 21 tasks are practice and 5 are check-only.
- `curriculum.start_state` runs the setup moves one after another. The 98 older starts came out identical. `write --set first|wide|check` picks the set.
- `progress.rules_for` reads milestones from a task's verified goal when the table has none.
- `train_sft.check_tasks` refuses the seven check tasks of D025.

## How it closes the tasks
- T038: 5 tests. All 52 starts reached the rules engine's goal in the 3D simulator with their checked last move.

## Open issues
- plate_store_dinner is out, by D030's own rule: its fridge door is closed at the start, so its checked last move fails. That leaves 21 new practice tasks, not 22.
- The simulator's own success check is stricter than the rules engine's goal. It passed 12 of these 52.
- D025 asks for 10 distinct prompts per practised task and D020 for a clean finish in every task. With 24 tasks both are hard to reach in the first round.

## Verification log

- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W037@88403b, T038@29b0ce; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W037@f8843f, T038@29b0ce; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D024 edit. plan_check.py no longer rejects a finished move. Usable 4B moves go from 18 to 80. (against W037@31b9cd, T038@29b0ce; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W037@6ce9c8, T038@29b0ce; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W037@ae73b2, T038@29b0ce; tests 5/5 pass (pytest))
