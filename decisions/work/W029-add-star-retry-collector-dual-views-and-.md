---
id: W029
title: Add STaR retry collector, dual views, and varied request seeds
status: done
date: 2026-12-20
agent: Antigravity
closes: [T028]
files: ["star.py", "tests/test_star.py", "benchmarks/2026-12-20-star-probe-1/board_log.json", "benchmarks/2026-12-20-star-probe-1/live_sim_metrics.json", "benchmarks/2026-12-20-star-probe-1/live_sim_trajectories.jsonl", "benchmarks/2026-12-20-star-probe-1/star_log.json", "benchmarks/2026-12-20-star-probe-1/summary.md"]
depends_on: [W005, W007, W024, W028]
verified: {"W005": "ef701e7fe6", "W007": "8d57638439", "W024": "166b6f0d71", "W028": "13a83ac31c", "T028": "64331b7ba4"}
test_result: "8/8 pass (pytest)"
tested_fp: "149b09be89"
---

## Work
- Added `star.py`:
  - `request_seed(base_seed, episode, turn, agent, retry)` for deterministic, varied 31-bit vLLM request seeds (applied thread-safely via a `threading.local()` property on `VllmPolicy.seed` in `main()`).
  - `check_collection_tasks(tasks, allow_dev=False)` refusing sealed test tasks always and the dev task unless explicitly allowed.
  - `target_state_hint()`, `hint_text()`, and `collect_turn()` running attempt 0 unassisted, retry 1 with the violated precondition, and retries 2-3 with unsatisfied milestone state (no tool prescription, capped at 3 retries).
  - `build_views(trace, attempt_log, reads=None, allow_recovery=True)` attaching replay-clean `prevention` views and optional ordinary-error-only `recovery` views (no hint text) on one joint unit so `Sampler` draws the unit once.
  - `first_attempt_mastery()` delegating attempt-0-only outcomes to `sampler.mastery()`, and `summary_stats()` reporting clean vs assisted units, kinds, views, and hint levels.
  - `main()` live entry point combining `claim.adapt`/`broadcast`, `LiveBoard(defer_posts=True)`, `FsmMirror` validation, thread-safe varied seeds (`create=True` on `VllmPolicy.seed`), and STaR retries (saving `board_log.json` and `star_log.json`).
- Added `tests/test_star.py` with 8 tests covering every `T028` requirement.
- Ran live 4-episode probe `benchmarks/2026-12-20-star-probe-1/` on pod `dozdkioa71f51m` (A40, 333s, ~$0.055 compute; account balance `$9.30` -> `$9.20`).

## How it closes the tasks
- `T028`: all 8 named tests pass; `star.py` ran end-to-end against live vLLM (`154/154` exact board/trajectory turn sync, `39/46` rejected turns repaired in-turn, `1` verified STaR-assisted unit `sugar_cube_1_retrieved` with `prevention` and `recovery` views, `0` completions, `0` handoffs).

## Open issues
- Yield on the untrained 2B model from pure STaR alone is very low (1 single-robot pickup milestone, 0 handoffs in 4 episodes); see `benchmarks/2026-12-20-star-probe-1/summary.md` for cold-start pivot options.
- `validate_reply()` checks `FsmMirror` preconditions, `wait_for_signal`, `communicate`, and `get_image` with images attached, but does not yet validate individual `get_image` view names or simultaneous two-agent resource conflicts in-turn (those still return ordinary RoboTalk errors).
- Pod `dozdkioa71f51m` (`$0.59/h`) is still running pending Samuel's decision to run the next probe or stop it.
- Tokenized multimodal batch construction (connecting `view_data` to images and LoRA training) is still a separate next step.

## Verification log

- 2026-12-20 by Antigravity: Verified star.py and tests/test_star.py against T028, D006-D009, D012, D018, and METHODOLOGY section 3. (against W005@014480, W007@0df5eb, W024@f28957, W028@58a439, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-20 by Antigravity: Re-verified after adding create=True to VllmPolicy.seed patch and archiving live star-probe-1 outputs (154/154 sync, 39/46 repaired, 1 verified unit). (against W005@014480, W007@0df5eb, W024@f28957, W028@58a439, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-20 by Antigravity: Re-verified after T029 added D019 cue and clean capture to star.py. (against W005@014480, W007@0df5eb, W024@f28957, W028@58a439, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W005@ae4620, W007@bdcc6c, W024@1fb975, W028@583e92, T028@64331b; tests 8/8 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W005@5ea404, W007@2ae133, W024@e4187d, W028@107163, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W005@106480, W007@3c2d91, W024@c26bb1, W028@a6f25c, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W005@106480, W007@3c2d91, W024@5760af, W028@c44ac9, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-22 by Claude: Read against the D023 changes in star.py, train_sft.py and curriculum.py. Runs without a resume plan behave as before. (against W005@106480, W007@3c2d91, W024@5760af, W028@c44ac9, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W005@106480, W007@3c2d91, W024@d6ff01, W028@a3b356, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-22 by Claude: Read against the star.py and train_sft.py change: the plan is stored and trained, and runs without a plan behave as before. (against W005@106480, W007@3c2d91, W024@d78080, W028@353e93, T028@64331b; tests 8/8 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W005@ef701e, W007@8d5763, W024@166b6f, W028@13a83a, T028@64331b; tests 8/8 pass (pytest))
