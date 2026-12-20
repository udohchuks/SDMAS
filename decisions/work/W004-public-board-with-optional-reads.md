---
id: W004
title: Public board with optional reads
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T004]
files: ["board.py", "tests/test_board.py"]
depends_on: []
verified: {"T004": "091e3b275e"}
test_result: "7/7 pass (pytest)"
tested_fp: "7acdaba0d3"
---

## Work
board.Board holds public posts. post and act share one action slot per tick. commit publishes a tick's posts in agent order. unread, read and releases_for give each robot its own view and cursor.

## How it closes the tasks
T004: same-tick posts stay invisible, submission order does not matter, cursors are independent, reads are once per tick, releases carry no text, and reset clears the episode.

## Open issues
Pure Python. Not yet wired into RoboTalk's scheduler or prompts; that needs the live agent loop. Native `communicate` still uses RoboTalk's own delivery.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read T004 and D006. Ran the seven board tests. (against T004@091e3b; tests 7/7 pass (pytest))
