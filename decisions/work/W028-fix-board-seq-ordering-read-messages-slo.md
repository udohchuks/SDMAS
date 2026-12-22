---
id: W028
title: Fix board seq ordering, read_messages slot sync, and post confirmation
status: done
date: 2026-12-20
agent: Antigravity
closes: [T027]
files: ["liveboard.py", "extract.py", "claim.py", "tests/test_liveboard.py", "tests/test_extract.py"]
depends_on: [W023, W024, W025]
verified: {"W023": "b8b92e8375", "W024": "166b6f0d71", "W025": "37d9b07f97", "T027": "794c2dbd73"}
test_result: "5/5 pass (pytest)"
tested_fp: "d781ce1613"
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
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W023@7d982a, W024@1fb975, W025@71e576, T027@794c2d; tests 5/5 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W023@dbc166, W024@e4187d, W025@f6b53a, T027@794c2d; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W023@f92878, W024@c26bb1, W025@c1dc3e, T027@794c2d; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W023@f435b1, W024@5760af, W025@7b06ba, T027@794c2d; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W023@ad1805, W024@d6ff01, W025@60ccb5, T027@794c2d; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the claim.py change: its own functions are unchanged. fact_lines replaces holding_line and adapt adds the plan request. (against W023@409dfd, W024@d78080, W025@451783, T027@794c2d; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W023@b8b92e, W024@166b6f, W025@37d9b0, T027@794c2d; tests 5/5 pass (pytest))
