---
id: D024
title: The robot writes a short plan before each move
status: accepted
date: 2026-12-22
depends_on: [D008, D011, D020, D022]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D008": "25a0751b12", "D011": "60073ea7ed", "D020": "a309abb4a6", "D022": "13f9083c9c"}
approval: "drop it"
approved_fp: "78656300c9"
---

## Decision
Before each call the model writes one line in a fixed form, from what it sees now: `Plan: cup -> dining_table; alcohol -> dining_table`. At most 3 steps and 40 tokens. The plan is the model's own. Nothing outside the model writes or corrects it.
Before SFT, the state machine checks each plan. It must name real IDs, claim nothing false about what is held, and its first step must fit the call that follows.
A planned move that is already done does not make the plan wrong.
It must not take an object that the partner has already claimed in a board post this robot has read.
A bad plan drops that step as a training target. The rest of the attempt stays. If the dropped step earned the milestone, drop that segment.
The plain prompt asks for the plan, so training and every evaluation use the same form.

## Why
Samuel: "the robot should be a ble to look at the current observation and tell the next moves", and "we might need to filter the reasoning".
Today there is no room for it: the prompt asks for one tool call only, star.py does not store text before the call, and train_sft.py writes that text as empty. Round 1 replies took 0.96 s plus 0.0052 s per token, so 40 tokens add about 0.2 s, or 17%, per reply.

## Rules out
Long free reasoning: 134 round 1 replies wrote about 236 tokens and no call. Plans written by the engine. Showing one robot's plan to the other.

## Verification log
- 2026-12-22 by Claude: Checked against D008, D011, D020 and D022. Token cost measured on 1,169 round 1 replies. (against D008@25a075, D011@60073e, D020@a309ab, D022@13f908)
- 2026-12-22 by Claude: Added Samuel's claim filter before approval. A claim counts once the robot has read it, because D006 makes reading optional. (against D008@25a075, D011@60073e, D020@a309ab, D022@13f908)
- 2026-12-22 approved by Samuel: "yes"
- 2026-12-22 approved by Samuel: "drop it"
