---
id: T027
title: Fix board seq ordering, read_messages slot sync, and post confirmation
status: active
date: 2026-12-20
implements: [D006, D008, D018]
depends_on: [T022, T023]
tests: ["tests/test_extract.py::TestBoardSyncFixes::test_board_reads_sorts_same_tick_posts", "tests/test_extract.py::TestBoardSyncFixes::test_prefix_rejects_blocked_wait", "tests/test_liveboard.py::TestBoardSyncFixes::test_unoffered_and_repeat_read_logs_act", "tests/test_liveboard.py::TestBoardSyncFixes::test_invalid_post_not_published", "tests/test_liveboard.py::TestBoardSyncFixes::test_deferred_post_requires_confirmation"]
assignee: "Antigravity"
verified: {"T022": "3cbc53d901", "T023": "6a8c1de305", "D006": "fa1987b756", "D008": "25a0751b12", "D018": "255a3f7bdd"}
---

## Goal
Ensure `extract.board_reads()` assigns post sequence IDs in the same `(tick, agent_index)` order as `board.Board.commit()`, `_clean_prefix()` also rejects `run.blocked`, `liveboard.LiveBoard.turn()` logs unoffered/repeated `read_messages` calls as slot-consuming `act` events, invalid `communicate` arguments (such as `message: null` or extra keys) never post to the board, and `claim.py` publishes a staged post only after RoboTalk accepts it via `deliver()` (converting rejected posts to `act`).

## Tests
- `test_board_reads_sorts_same_tick_posts`: when `agent_1` posts before `agent_0` in the same tick, `board_reads()` matches `Board.commit()` sequence IDs so each reader sees the partner's post.
- `test_prefix_rejects_blocked_wait`: `_clean_prefix()` returns `False` when `run.blocked` is non-empty even if `step_error`, `conflicts`, and `protocol` are empty.
- `test_unoffered_and_repeat_read_logs_act`: calling `read_messages` when nothing is unread, or a second time in the same cycle, spends the slot and appends an `act` event with `tool: "read_messages"`.
- `test_invalid_post_not_published`: `communicate` with `message: null`, whitespace-only message, or an unknown argument key posts nothing and logs `act` with `tool: "communicate"`.
- `test_deferred_post_requires_confirmation`: with `defer_posts=True`, a valid post stays unpublished if rejected via `deliver(error=...)` or flushed at `next_cycle()`, and publishes on accepted `deliver()`.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Antigravity
- 2026-12-20 by Antigravity: Checked D006 (public board, tick-boundary commit, accepted posts only, optional read once per cycle), D008 (clean prefixes and board-aligned local views), D018 (nonblocking claims), T022 and T023. (against T022@3cbc53, T023@6a8c1d, D006@fa1987, D008@25a075, D018@255a3f)
