---
id: W037
title: Drop wrong plans before training
status: done
date: 2026-12-22
agent: Claude
closes: [T036]
files: ["plan_check.py", "train_sft.py", "tests/test_plan_check.py"]
depends_on: [W036]
verified: {"W036": "c3dca528e5", "T036": "0a256cd3cb"}
test_result: "4/4 pass (pytest)"
tested_fp: "ebae251c9f"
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
