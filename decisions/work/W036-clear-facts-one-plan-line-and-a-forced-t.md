---
id: W036
title: Clear facts, one plan line and a forced tool call
status: done
date: 2026-12-22
agent: Claude
closes: [T035]
files: ["turn_form.py", "claim.py", "star.py", "resume.py", "train_sft.py", "serve.py", "tests/test_turn_form.py", "tests/test_holding.py", "tests/test_resume.py"]
depends_on: [W034, W035]
verified: {"W034": "e21d0d3af8", "W035": "29ee972c11", "T035": "928180fd92"}
test_result: "9/9 pass (pytest)"
tested_fp: "6db684e38a"
---

## Work
- `turn_form.py` holds the reply form: a plan line, the marker tokens and one call. It adds the form to each chat request, so RoboTalk is not edited.
- `claim.fact_lines` replaces `holding_line`: the robot's own state first, then the names line where an ID and its type differ.
- `star.py` stores the plan beside each reply, `resume.py` carries it into replays, and `train_sft.target_message` writes it before the call.
- `serve.command(model=)` serves the 2B or the 4B with the same settings.

## How it closes the tasks
- T035: 9 tests, one or more for each rule. On the pod, 24 of 24 replies from each model held a plan and a call, with at most 95 tokens. A 14-attempt run through the 3D simulator gave 131 of 131.

## Open issues
- The untrained 2B often writes a plan that names nothing real, such as "I -> I". The filter in T036 keeps such steps out of training. Whether a poor plan harms the move is not measured.
- The marker token numbers belong to the Qwen3.5 tokenizer. Another model family needs its own.

## Verification log

- 2026-12-22 by Claude: Checked each change against D024, D026, D027 and D028, and on both real models on the pod. (against W034@63a24c, W035@e2a462, T035@928180; tests 9/9 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W034@e21d0d, W035@29ee97, T035@928180; tests 9/9 pass (pytest))
