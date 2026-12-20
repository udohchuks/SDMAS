---
id: T022
title: Wire board.py into live runs
status: active
date: 2026-12-20
implements: [D006, D018]
depends_on: [T004, T021]
tests: ["tests/test_liveboard.py::TestLiveBoard::test_post_visible_next_cycle", "tests/test_liveboard.py::TestLiveBoard::test_prompt_shows_count_not_text", "tests/test_liveboard.py::TestLiveBoard::test_read_is_free_and_once", "tests/test_liveboard.py::TestLiveBoard::test_read_posts_stay_in_prompt", "tests/test_liveboard.py::TestLiveBoard::test_no_native_text_delivery", "tests/test_liveboard.py::TestLiveBoard::test_release_kept", "tests/test_liveboard.py::TestLiveBoard::test_turn_flow"]
verified: {"T004": "091e3b275e", "T021": "80bbff2bd0", "D006": "fa1987b756", "D018": "255a3f7bdd"}
---

## Goal
Samuel: "you din't wire the board.py ensure the implementation is exactly as intended". Live claim.py runs use board.Board as D006 states: posts commit at the cycle boundary, each prompt shows only the unread count, read_messages is optional, free and once per cycle, and no teammate text is injected. RoboTalk stays pinned; scheduler releases still wake waiters.

## Tests
- test_post_visible_next_cycle: a post is unread for the partner only from the next decision cycle; the sender never counts its own post.
- test_prompt_shows_count_not_text: the prompt shows "Board: N unread" and never the unread text.
- test_read_is_free_and_once: read_messages regenerates in the same cycle without a RoboTalk step, is offered once per cycle, and only when a post is unread.
- test_read_posts_stay_in_prompt: posts a robot has read stay in its later prompts.
- test_no_native_text_delivery: RoboTalk no longer copies a teammate's message into the reader's history; own steps are kept.
- test_release_kept: a post with releases still reaches RoboTalk with releases and a filled recipient, so the scheduler wakes the waiter.
- test_turn_flow: each robot's turn uses exactly one board slot (post or act), and read_messages uses none.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read D006, D018, T004 and T021. D006 rules out automatic text injection, so the claim reminder goes. Tests named before code. (against T004@091e3b, T021@00b0bc, D006@fa1987, D018@255a3f)
- 2026-12-20 by Claude (SDMAS session): Added the unread-only read offer to test_read_is_free_and_once. (against T004@091e3b, T021@80bbff, D006@fa1987, D018@255a3f)
