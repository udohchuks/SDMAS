---
id: W028
title: Fix board seq ordering, read_messages slot sync, and post confirmation
status: done
date: 2026-12-20
agent: Antigravity
closes: [T027]
files: ["liveboard.py", "extract.py", "claim.py", "tests/test_liveboard.py", "tests/test_extract.py"]
depends_on: [W023, W024, W025]
verified: {"W023": "ae07259b8b", "W024": "f289572158", "W025": "08d1945ba4", "T027": "794c2dbd73"}
test_result: "5/5 pass (pytest)"
tested_fp: "355b0fab87"
---

## Work
- `extract.py`: `board_reads()` now sorts post entries carrying `tick` by `(tick, agent_index)` to match `board.Board.commit()` sequence IDs instead of event arrival order; `_clean_prefix()` also rejects `run.blocked`.
- `liveboard.py`: added `_valid_post()` to reject non-string, whitespace-only, or unknown-key `communicate` args (never publishing `"None"` or malformed posts); `LiveBoard.turn()` now spends the slot and logs an `act` event for unoffered/repeated `read_messages` and invalid `communicate` calls; added `defer_posts`, `confirm()`, `reject()`, and `next_cycle()` flushing so staged posts publish only after RoboTalk accepts them; `private_deliver(original, live=None)` confirms accepted self-`communicate` steps and rejects ones carrying `error`.
- `claim.py`: `main()` creates `LiveBoard(defer_posts=True)` and passes `board` into `liveboard.private_deliver()`.

## How it closes the tasks
- `T027`: all five named tests in `tests/test_extract.py::TestBoardSyncFixes` and `tests/test_liveboard.py::TestBoardSyncFixes` failed before the code edits and now pass.

## Open issues
- `liveboard.view()` repeats all previously read posts verbatim every turn (fine for correctness; watch context growth on longer episodes).
- `liveboard.tool_call()` inspects only the first `<tool_call>` block, matching RoboTalk's `parse_first_qwen_tool_call`.
- `progress.handoffs()` intentionally keeps `T023`'s skip-own-failure behavior and stops at the first partner failure to avoid inventing secondary partner links.
- `look_once.py`/`agree.py` keep `T025`/`W026`'s explicit `intermediate` default and `full` refusal (`claim.py` uses `unguided`).

## Verification log

- 2026-12-20 by Antigravity: Verified T027 changes in liveboard.py, extract.py, claim.py, tests/test_liveboard.py, and tests/test_extract.py. (against W023@ae0725, W024@f28957, W025@08d194, T027@794c2d; tests 5/5 pass (pytest))
