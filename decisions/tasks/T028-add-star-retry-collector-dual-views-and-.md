---
id: T028
title: Add STaR retry collector, dual views, and varied request seeds
status: active
date: 2026-12-20
implements: [D006, D007, D008, D009, D012, D018]
depends_on: [T005, T007, T023, T027]
tests: ["tests/test_star.py::TestStar::test_request_seed_varies", "tests/test_star.py::TestStar::test_retry_escalation_no_prescription", "tests/test_star.py::TestStar::test_dual_views_and_no_hint_leak", "tests/test_star.py::TestStar::test_recovery_disabled_when_disallowed", "tests/test_star.py::TestStar::test_first_attempt_mastery_uninflated", "tests/test_star.py::TestStar::test_sampler_draws_dual_view_once", "tests/test_star.py::TestStar::test_collection_guard_blocks_test_and_dev", "tests/test_star.py::TestStar::test_summary_stats_separates_assisted"]
assignee: "Antigravity"
verified: {"T005": "b6a4dacf88", "T007": "0818b628d2", "T023": "6a8c1de305", "T027": "794c2dbd73", "D006": "fa1987b756", "D007": "3abb93997e", "D008": "25a0751b12", "D009": "237d233b7a", "D012": "c96b31e4e5", "D018": "255a3f7bdd"}
---

## Goal
Build the local, zero-spend STaR-style simulator-guided retry pipeline (`star.py`) under `METHODOLOGY.md` section 3: vary vLLM request seeds per rollout/turn/retry (thread-safely), allow up to three collection-only retries (precondition error then unsatisfied milestone state, without prescribing tool calls), extract replay-clean `prevention` and ordinary-error-only `recovery` views on the same episode unit without leaking privileged hints, keep first-attempt mastery separate from retry-assisted successes, guard collection against sealed test/dev tasks, and summarize yield.

## Tests
- `test_request_seed_varies`: `request_seed()` is deterministic and differs across episodes, turns, agents, and retries.
- `test_retry_escalation_no_prescription`: `collect_turn()` runs attempt 0 with no hint, retry 1 with the violated precondition, retries 2-3 with unsatisfied milestone state, stops on first valid reply or after `max_retries=3`, and never prescribes a tool call.
- `test_dual_views_and_no_hint_leak`: `build_views()` keeps a retry-repaired unit once with both `prevention` (clean, no error, no hint) and `recovery` (mistake + ordinary error masked at 0, verified correction at 1, no hint text).
- `test_recovery_disabled_when_disallowed`: setting `allow_recovery=False` omits `recovery` views while keeping verified `prevention` views.
- `test_first_attempt_mastery_uninflated`: `first_attempt_mastery()` counts only attempt-0 outcomes so retry-repaired milestones do not raise `p`.
- `test_sampler_draws_dual_view_once`: dual-view units appear once in `Sampler.units` so a single draw picks the unit once and then one eligible view.
- `test_collection_guard_blocks_test_and_dev`: `check_collection_tasks()` refuses sealed test tasks always and refuses the development task unless explicitly allowed.
- `test_summary_stats_separates_assisted`: `summary_stats()` reports first-attempt vs assisted units, handoff vs milestone counts, hint levels, and prevention vs recovery views.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Antigravity
- 2026-12-20 by Antigravity: Checked D006-D009, D012, D018, T005, T007, T023, T027 and METHODOLOGY section 3 STaR dual-view rules. (against T005@b6a4da, T007@0818b6, T023@6a8c1d, T027@794c2d, D006@fa1987, D007@3abb93, D008@25a075, D009@237d23, D012@c96b31, D018@255a3f)
