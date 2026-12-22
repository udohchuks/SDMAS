---
id: W034
title: Add the holding line to every live prompt
status: done
date: 2026-12-22
agent: Claude
closes: [T033]
files: ["claim.py", "star.py", "tests/test_holding.py"]
depends_on: [W023, W033]
verified: {"W023": "f435b13b49", "W033": "aff1a8816c", "T033": "ad8b4fe48b"}
test_result: "3/3 pass (pytest)"
tested_fp: "8cece4db48"
---

## Work
- `claim.holding_line()` writes the line from the rules engine's current state.
- `claim.main()`, used for evaluation, and `star.main()` both pass it to `claim.adapt()`.
- It is part of attempt 0's prompt, so the stored training prompt has it too.

## How it closes the tasks
- T033: the tests run both main functions with a scripted model and read every prompt sent.

## Open issues
- Earlier runs had no such line. Compare only runs that share the same prompt.

## Verification log

- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W023@f435b1, W033@aff1a8, T033@ad8b4f; tests 3/3 pass (pytest))
