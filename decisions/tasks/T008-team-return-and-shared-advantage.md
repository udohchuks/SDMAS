---
id: T008
title: Team return and shared advantage
status: active
date: 2026-12-20
implements: [D010]
depends_on: []
tests: ["tests/test_returns.py::TestReturns::test_success_beats_failure", "tests/test_returns.py::TestReturns::test_cost_fractions", "tests/test_returns.py::TestReturns::test_progress_increments", "tests/test_returns.py::TestReturns::test_shared_advantage", "tests/test_returns.py::TestReturns::test_skip_no_variation", "tests/test_returns.py::TestReturns::test_loss"]
assignee: "Claude (SDMAS session)"
verified: {"D010": "269e0e5efb"}
---

## Goal
Compute the team return, the shared group advantage and the policy-gradient loss exactly as METHODOLOGY section 5 writes them, in plain Python.

## Tests
- test_success_beats_failure: the cheapest-scoring success (0.80 with these weights, at least 0.55) scores above the best failure (0.25).
- test_cost_fractions: token and action costs are clipped to [0, 1]; reads cost tokens but no action slot.
- test_progress_increments: the increments of P(t) sum to P(final) - P(initial).
- test_shared_advantage: A_g = (R_g - mean) / (population std + epsilon), the same for both robots.
- test_skip_no_variation: a group with equal returns is skipped.
- test_loss: L = -mean(A_g * (logp_A + logp_B)).

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D010 and METHODOLOGY section 5: return formula, clipping, shared advantage, skip rule. (against D010@269e0e)
- 2026-12-20 by Claude (SDMAS session): Success test now states the true minimum (0.80 with these weights, at least 0.55). Checked against D010. (against D010@269e0e)
