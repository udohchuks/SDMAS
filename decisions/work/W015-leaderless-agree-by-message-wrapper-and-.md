---
id: W015
title: Leaderless agree-by-message wrapper and tool-call scoring
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T013]
files: ["agree.py", "tests/test_agree.py", "tests/__init__.py"]
depends_on: [W014]
verified: {"W014": "7032c7b3ae", "T013": "2d2a19ffb8"}
test_result: "5/5 pass (pytest)"
tested_fp: "65168c14ff"
---

## Work
`agree.adapt` applies look_once and adds the agree-by-message rule, which names no leader or phase. `agree.tool_quality` counts replies, valid tool calls, physical actions proposed and accepted per tool, and the top physical rejection causes. `tests/__init__.py` lets the new tests reuse the look-once fixtures.

## How it closes the tasks
T013: all five tests pass; the full suite passes (68).

## Open issues
The live leaderless run is stored as its own benchmark run.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read agree.py against D016's rules; checked the rule text has no leader words. Ran the five tests and the full suite. (against W014@bec1d3, T013@2d2a19; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Fixed tool_quality: a physical call counts as accepted only when RoboTalk's sim_success is not False, and its cause falls back to sim_error (matches live_sim_eval lines 1789-1799, 1939). Extended test_tool_quality_counts with a simulator failure. (against W014@bec1d3, T013@2d2a19; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): agree.py now refuses full mode through look_once.arguments (T025). The agree rule is unchanged. (against W014@47ee92, T013@2d2a19; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked agree.py after T025: uses look_once.arguments() to refuse full mode. (against W014@47ee92, T013@2d2a19; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W014@55f6ba, T013@2d2a19; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the W036 and W037 diff. None of its files changed, only a record it builds on. (against W014@7032c7, T013@2d2a19; tests 5/5 pass (pytest))
