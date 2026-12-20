---
id: W008
title: Team return and shared advantage
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T008]
files: ["returns.py", "tests/test_returns.py"]
depends_on: []
verified: {"T008": "5a375b3896"}
test_result: "6/6 pass (pytest)"
tested_fp: "82e56c5c64"
---

## Work
returns.cost_fractions, increments, team_return, advantages and policy_loss implement METHODOLOGY section 5 in plain Python.

## How it closes the tasks
T008: success always beats failure, costs clip and reads use no slot, increments sum to the total, the advantage uses the population std, flat groups are skipped, and the loss sums both robots.

## Open issues
METHODOLOGY says a maximum-cost success scores "at least 0.55". With weights 0.10 and 0.10 the true minimum is 0.80. The claim holds but is loose. The torch version of the loss is written when the model is loaded.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the task and its decision. Ran its tests. (against T008@5a375b; tests 6/6 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): returns.py now refuses empty groups, zero budgets and progress outside 0 to 1 (T026). Formulas unchanged. (against T008@5a375b; tests 6/6 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked returns.py after T026: added input bounds guards; formulas unchanged. (against T008@5a375b; tests 6/6 pass (pytest))
