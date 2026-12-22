---
id: W021
title: Make teammate claims visible at tool selection
status: done
date: 2026-12-20
agent: Codex
closes: [T020]
files: ["claim.py", "delivery.py", "tests/test_team_prompt.py", "benchmarks/claim-nudge-probe.json"]
depends_on: [W020]
verified: {"W020": "82090a2672", "T020": "9eac42b747"}
test_result: "5/5 pass (pytest)"
tested_fp: "53dacd2354"
---

## Work
claim.adapt identifies the speaker and intended recipient. It asks for one initial claim, action without confirmation and short updates when work changes, finishes or stalls. A reminder places the latest incoming intention beside the goal in the final user turn. delivery.requests passes the acting ID just as RoboTalk does. When the acting robot has not posted its own claim yet, the reminder also asks it to use communicate now, starting with 'I will'.

## How it closes the tasks
T020 covers both sender identities, prompt wording and reminder filtering. On the live Qwen3.5-2B server, the system rule alone gave four duplicate choices. With the contextual reminder, both agents selected cube 2 when the other claimed 1 and cube 1 when the other claimed 2.

Nudge probe (benchmarks/claim-nudge-probe.json, same four cases, temperature zero): without the explicit pick-up instruction, the recipient chose the unclaimed cube in 4 of 4 cases. Three replies announced it with communicate to the right partner. One tried place_on_object for a cube it was not holding. With the explicit instruction, 4 of 4 picked up the unclaimed cube.

## Open issues
This was a four-case text diagnostic with scripted claims, an explicit request to select the unclaimed cube and temperature zero. It guided prompt development. It does not establish spontaneous messaging, full task success or generalization. The reminder recognizes I will and I'll prefixes in the pinned private-history format. A newer partner update supersedes the reminder. The earlier W018 and W020 results refer to the previous prompt.

## Verification log

- 2026-12-20 by Codex: Reviewed T020 and upstream records. Checked the shared goal, both identities, next-turn action and latest claim reminder. (against W020@bc8fc0, T020@d57379; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Continued Codex's T020 work: added the 'use communicate now' nudge when the acting robot has no unfailed claim of its own, as test_latest_claim expects. The nudge never blocks an action (D018). (against W020@db4b3f, T020@d57379; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Added the nudge probe result file and its summary. Read the stored replies against the four delivery cases. (against W020@db4b3f, T020@d57379; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): test_identity now expects 'Your teammate is' instead of 'send messages only to', per Samuel's public-message rule. The nudge is unchanged. (against W020@5fcb7a, T020@d57379; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py gained hide_recipients and safer broadcast (T021); this record's behaviour is unchanged. (against W020@5edc53, T020@d57379; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py now wires liveboard and has no reminder (T022, D006 rules out injected text). This record's own behaviour is otherwise unchanged. (against W020@bc43e4, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py edits are T024 only; the team prompt and no-injection rule are unchanged. (against W020@e993c2, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked claim.py after T024/T027; prompt rules preserved with board-only delivery. (against W020@5290bd, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W020@43cb18, T020@9eac42; tests 5/5 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W020@3faa5c, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W020@6658d9, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W020@be6316, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W020@0ebd5d, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the claim.py change: its own functions are unchanged. fact_lines replaces holding_line and adapt adds the plan request. (against W020@19dcf0, T020@9eac42; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W020@82090a, T020@9eac42; tests 5/5 pass (pytest))
