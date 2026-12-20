---
id: W025
title: Fix claim.py reply rewriting
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T024]
files: ["claim.py", "tests/test_public.py"]
depends_on: [W022, W023]
verified: {"W022": "f542238c7e", "W023": "ae07259b8b", "T024": "42a2b9092c"}
test_result: "4/4 pass (pytest)"
tested_fp: "178423735b"
---

## Work
broadcast walks every tool_call block, fills the partner only in communicate calls whose arguments are an object or absent, and rebuilds the reply in its own class with its attributes. Recipient hiding parses the JSON after args= on communicate history lines and removes only the to key.

## How it closes the tasks
The 4 T024 tests pass and fail on the previous claim.py.

## Open issues
None.

## Verification log

- 2026-12-20 by Antigravity: Verified T024 changes in claim.py and tests/test_public.py. (against W022@f54223, W023@ae0725, T024@42a2b9; tests 4/4 pass (pytest))
