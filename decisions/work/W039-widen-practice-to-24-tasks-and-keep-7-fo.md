---
id: W039
title: Widen practice to 24 tasks and keep 7 for checking
status: done
date: 2026-12-22
agent: Claude
closes: [T038]
files: ["splits/practice_starts.json", "curriculum.py", "progress.py", "resume.py", "star.py", "train_sft.py", "tests/test_practice.py", "tests/test_sft_fixes.py"]
depends_on: [W037]
verified: {"W037": "88403bce93", "T038": "29b0ce5ffc"}
test_result: "5/5 pass (pytest)"
tested_fp: "dd2a4ffee3"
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
