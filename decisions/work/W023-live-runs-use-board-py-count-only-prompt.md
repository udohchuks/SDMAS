---
id: W023
title: Live runs use board.py: count-only prompts, optional free reads
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T022]
files: ["liveboard.py", "claim.py", "tests/test_liveboard.py", "tests/test_public.py", "tests/test_team_prompt.py", "benchmarks/2026-12-20-board-smoke/board_log.json", "benchmarks/2026-12-20-board-smoke/live_sim_metrics.json"]
depends_on: [W004, W022]
verified: {"W004": "c61ea5b4c4", "W022": "c73c913c09", "T022": "3cbc53d901"}
test_result: "7/7 pass (pytest)"
tested_fp: "d25644496d"
---

## Work
liveboard.py runs board.Board inside RoboTalk's live loop. A scheduler subclass starts a board tick at every decision cycle and commits the previous one. Every turn goes through LiveBoard.turn: a communicate reply becomes a board post, any other reply spends the robot's slot, and read_messages returns unread posts and asks the model again in the same cycle, with no RoboTalk step. Prompts show the unread count and the posts the robot chose to read. RoboTalk no longer copies teammate messages into a robot's history. claim.py drops the injected claim reminder (D006 rules out automatic text injection) and writes board_log.json beside each run.

## How it closes the tasks
tests/test_liveboard.py covers next-cycle visibility, count-only prompts, the free once-per-cycle read, read posts staying in later prompts, blocked native delivery, kept releases and slot use per turn.

Live smoke (benchmarks/2026-12-20-board-smoke): 4 episodes ran end to end with the board. Posts were read only in later cycles, and robots used read_messages. All 4 episodes reached 0 of the goal; in the lemon task both robots claimed the same job and repeated it.

## Open issues
Posts still reach RoboTalk with a filled recipient so its validator and scheduler release keys work. extract.py still builds training views from RoboTalk deliveries; training data must use board reads before training starts.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read liveboard.py and claim.py against D006 and T022; ran the 7 board tests and checked the live board log on the pod. (against W004@c61ea5, W022@27e0b1, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked liveboard.py/claim.py after T027: unoffered/repeat read_messages logs act, invalid posts rejected, deferred posts confirmed on accepted deliver(). (against W004@c61ea5, W022@f54223, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W004@c61ea5, W022@f6c4a3, T022@3cbc53; tests 7/7 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W004@c61ea5, W022@8ac36e, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W004@c61ea5, W022@c8d493, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W004@c61ea5, W022@5f06a6, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W004@c61ea5, W022@121f08, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the claim.py change: its own functions are unchanged. fact_lines replaces holding_line and adapt adds the plan request. (against W004@c61ea5, W022@401270, T022@3cbc53; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W004@c61ea5, W022@c73c91, T022@3cbc53; tests 7/7 pass (pytest))
