---
id: W037
title: Drop wrong plans before training
status: done
date: 2026-12-22
agent: Claude
closes: [T036]
files: ["plan_check.py", "train_sft.py", "tests/test_plan_check.py"]
depends_on: [W036]
verified: {"W036": "e144b79ddf", "T036": "6d5a42bc5f"}
test_result: "4/4 pass (pytest)"
tested_fp: "e60f79b71a"
---

## Work
- `plan_check.why_wrong` compares one plan with the state before the call and with the partner posts this robot has read.
- `train_sft.drop_wrong_plans` removes those steps as targets, and the segment too when the step earned its milestone. It reports a count for each reason.
- Runs stored before the plan line pass unchanged.

## How it closes the tasks
- T036: 4 tests: false plans, the fit with the call, the partner's claim, and the effect on real training examples.

## Open issues
- A claim is read from posts that start with "I will" and name an object ID. A claim in other words is missed.

## Verification log

- 2026-12-22 by Claude: Checked the filter against each sentence of D024. (against W036@251cb4, T036@0a256c; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W036@c3dca5, T036@0a256c; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W036@2f1128, T036@0a256c; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the D024 edit. plan_check.py no longer rejects a finished move. Usable 4B moves go from 18 to 80. (against W036@994df9, T036@6d5a42; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W036@62d395, T036@6d5a42; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W036@e144b7, T036@6d5a42; tests 4/4 pass (pytest))
