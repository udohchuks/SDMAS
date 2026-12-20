---
id: W022
title: Public message board: hide the recipient and broadcast every post
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T021]
files: ["claim.py", "tests/test_public.py", "benchmarks/public-board-probe.json"]
depends_on: [W021]
verified: {"W021": "ca516851c4", "T021": "66860d6872"}
test_result: "5/5 pass (pytest)"
tested_fp: "d8989fc705"
---

## Work
claim.py now shows communicate without a `to` field and describes it as a public board post. broadcast() rewrites each communicate reply to address every other robot before RoboTalk delivers it. With two robots that is the partner. The system prompt names the teammate and says messages are public. The reminder counts any partner claim, whatever its stored recipient.

## How it closes the tasks
tests/test_public.py checks the schema, the broadcast for no, self, partner and "all" recipients, the prompt, the reminder and unchanged non-message replies.

Live check (benchmarks/public-board-probe.json, Qwen3.5-2B, temperature zero): with no extra hint, 4 of 4 readers announced the unclaimed cube, the model sent no `to`, and every post went to the partner. Before this change, 3 of 4 posts named the sender and were never delivered.

## Open issues
RoboTalk's history lines still print the filled-in `to`. Broadcast covers two robots; a larger team needs RoboTalk delivery to every agent.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read claim.py against T021 and ran the five public-message tests. (against W021@ca5168, T021@66860d; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Added the live public-board probe and its summary. Checked each stored reply: no 'to' from the model, delivered to the claimer. (against W021@ca5168, T021@66860d; tests 5/5 pass (pytest))
