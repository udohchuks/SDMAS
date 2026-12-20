---
id: W023
title: Live runs use board.py: count-only prompts, optional free reads
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T022]
files: ["liveboard.py", "claim.py", "tests/test_liveboard.py", "tests/test_public.py", "tests/test_team_prompt.py", "benchmarks/2026-12-20-board-smoke/board_log.json", "benchmarks/2026-12-20-board-smoke/live_sim_metrics.json"]
depends_on: [W004, W022]
verified: {"W004": "c61ea5b4c4", "W022": "f542238c7e", "T022": "3cbc53d901"}
test_result: "7/7 pass (pytest)"
tested_fp: "2ab8880366"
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
