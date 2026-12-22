---
id: W022
title: Public message board: hide the recipient and broadcast every post
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T021]
files: ["claim.py", "tests/test_public.py", "benchmarks/public-board-probe.json"]
depends_on: [W021]
verified: {"W021": "0f8e3da3eb", "T021": "80bbff2bd0"}
test_result: "6/6 pass (pytest)"
tested_fp: "f30388c2d9"
---

## Work
claim.py now shows communicate without a `to` field and describes it as a public board post. broadcast() rewrites each communicate reply to address every other robot before RoboTalk delivers it. With two robots that is the partner. The system prompt names the teammate and says messages are public. The reminder counts any partner claim, whatever its stored recipient.

## How it closes the tasks
tests/test_public.py checks the schema, the broadcast for no, self, partner and "all" recipients, the prompt, the reminder and unchanged non-message replies.

Live check (benchmarks/public-board-probe.json, Qwen3.5-2B, temperature zero): with no extra hint, 4 of 4 readers announced the unclaimed cube, the model sent no `to`, and every post went to the partner. Before this change, 3 of 4 posts named the sender and were never delivered.

## Open issues
hide_recipients() strips `to` from communicate lines in the history the model reads, so the model never sees a recipient. RoboTalk still stores and validates `to` internally. Broadcast covers two robots; a larger team needs RoboTalk delivery to every agent.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read claim.py against T021 and ran the five public-message tests. (against W021@ca5168, T021@66860d; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Added the live public-board probe and its summary. Checked each stored reply: no 'to' from the model, delivered to the claimer. (against W021@ca5168, T021@66860d; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Read hide_recipients and the broadcast guards against T021; 6 public tests pass. (against W021@269557, T021@00b0bc; tests 6/6 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Public schema, broadcast and hidden recipients unchanged; test_no_text_injection replaces the reminder test. (against W021@afe56e, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Public schema unchanged; recipient hiding now parses the args JSON and broadcast covers every call (T024). (against W021@c0fa7c, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked claim.py after T024/T027: JSON-parsed recipient hiding and safe multi-call broadcast(). (against W021@032d32, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W021@bd9d43, T021@80bbff; tests 6/6 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W021@4d430d, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W021@013f15, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W021@e80658, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W021@371070, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-22 by Claude: Read against the claim.py change: its own functions are unchanged. fact_lines replaces holding_line and adapt adds the plan request. (against W021@dbf6c4, T021@80bbff; tests 6/6 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W021@0f8e3d, T021@80bbff; tests 6/6 pass (pytest))
