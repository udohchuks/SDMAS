---
id: T004
title: Public board with optional reads
status: active
date: 2026-12-20
implements: [D006]
depends_on: []
tests: ["tests/test_board.py::TestBoard::test_no_same_tick_read", "tests/test_board.py::TestBoard::test_order_independent", "tests/test_board.py::TestBoard::test_independent_cursors", "tests/test_board.py::TestBoard::test_one_read_per_tick", "tests/test_board.py::TestBoard::test_release_without_reading", "tests/test_board.py::TestBoard::test_one_action_slot", "tests/test_board.py::TestBoard::test_reset"]
assignee: "Claude (SDMAS session)"
verified: {"D006": "fa1987b756"}
---

## Goal
A public board for two robots. Posts commit at tick boundaries. Each robot sees an unread count, may read once per tick, and has its own cursor. Structured release keys wake a waiting robot without revealing text.

## Tests
- test_no_same_tick_read: a post is invisible during its own tick and readable from the next.
- test_order_independent: reversing submission order within a tick gives the same board.
- test_independent_cursors: reads advance only the reader's cursor; own posts are never unread; skipped posts stay available.
- test_one_read_per_tick: a second read in the same tick is refused, and reading never advances the tick.
- test_release_without_reading: a release key reaches the waiter while its unread text stays unread.
- test_one_action_slot: a robot can post once per tick, and a post uses its action slot.
- test_reset: reset clears posts, cursors and releases between episodes.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D006: tick-boundary commits, optional once-per-tick reads, per-reader cursors, explicit releases, no private channel. Tests named before code. (against D006@fa1987)
