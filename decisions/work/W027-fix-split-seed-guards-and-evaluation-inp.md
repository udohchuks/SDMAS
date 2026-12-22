---
id: W027
title: Fix split seed, guards and evaluation inputs
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T026]
files: ["split.py", "returns.py", "evaluate.py", "tests/test_split.py", "tests/test_returns.py", "tests/test_evaluate.py"]
depends_on: [W006, W008, W009]
verified: {"W006": "5601b19169", "W008": "e2f2ac3c31", "W009": "5f2f0884b7", "T026": "331468103a"}
test_result: "4/4 pass (pytest)"
tested_fp: "746ce3794f"
---

## Work
split.freeze records the seed it was given. returns.py refuses empty groups, zero budgets or horizons and progress outside 0 to 1. evaluate.select_checkpoint refuses empty scores and checkpoints scored on different scenes. evaluate.from_live turns RoboTalk live records into results keyed by task and trajectory.

## How it closes the tasks
The 4 T026 tests pass. The frozen manifest is unchanged because it used the default seed.

## Open issues
RoboTalk sends the same vLLM seed on every request; it is pinned (D004), so this stays a known limit in benchmarks/README.md.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read split.py, returns.py and evaluate.py against T026; the 4 new tests pass. (against W006@5601b1, W008@e2f2ac, W009@7aa39b, T026@331468; tests 4/4 pass (pytest))
- 2026-12-20 by Antigravity: Verified T026 changes in split.py, returns.py, evaluate.py, and their tests. (against W006@5601b1, W008@e2f2ac, W009@7aa39b, T026@331468; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W006@5601b1, W008@e2f2ac, W009@5f2f08, T026@331468; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W006@5601b1, W008@e2f2ac, W009@5f2f08, T026@331468; tests 4/4 pass (pytest))
