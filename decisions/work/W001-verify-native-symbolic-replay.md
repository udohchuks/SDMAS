---
id: W001
title: Verify native symbolic replay
status: done
date: 2026-12-20
agent: Codex
closes: [T002]
files: ["native.py", "tests/test_native.py"]
depends_on: []
verified: {"T002": "a3c894c682"}
test_result: "2/2 pass (pytest)"
tested_fp: "94b708bfe1"
---

## Work
native.replay loads the pinned AddLemonToFish example using the upstream concurrent validator.

## How it closes the tasks
T002 checks the original goal and a counterexample without the fridge opening.

## Open issues
Symbolic only. Linux, physical replay, and GPU compatibility remain unverified.

## Verification log

- 2026-12-20 by Codex: Checked D004 and T002 against the native fixture and closed-fridge counterexample. (against T002@a3c894; tests 2/2 pass (pytest))
- 2026-12-20 by Codex: Extracted fixture loading for reuse. Rechecked both original replay tests. (against T002@a3c894; tests 2/2 pass (pytest))
