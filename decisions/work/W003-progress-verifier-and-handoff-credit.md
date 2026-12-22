---
id: W003
title: Progress verifier and handoff credit
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T003]
files: ["progress.py", "tests/test_progress.py"]
depends_on: [W001]
verified: {"W001": "5c489f918f", "T003": "7976f0e880"}
test_result: "5/5 pass (pytest)"
tested_fp: "294640307f"
---

## Work
progress.trail wraps RoboTalk's concurrent validator and records the state change of every committed call. progress.handoffs credits an enabling action when replacing it with an observation makes the partner's later action fail. progress.milestones applies the AddLemonToFish rules.

## How it closes the tasks
T003: the fridge door (step 5, agent_0) is credited for the lemon pick-up (step 19, agent_1). A closed door gives no credit and no goal. A rejected call is never credited.

## Open issues
Milestone rules exist for AddLemonToFish only. The revocation test edits the final state, because no RoboTalk tool lifts the lemon off the plate. Symbolic replay only, RoboTalk f853248.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read T003 and W001. Ran the five progress tests against RoboTalk f853248. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-20 by Codex: Rechecked T003 and W001 after adding machine state and surviving placement credit. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W003 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): progress.py changed under T023: no forced opening exchange, physical-only credit, handoff search past own failures. Original T003 behaviour kept; its tests pass. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked progress.py after T023/T027: leaderless validator, physical-only milestone transitions, handoff skip-own-failure. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W001@5c489f, T003@7976f0; tests 5/5 pass (pytest))
