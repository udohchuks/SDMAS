---
id: T024
title: Fix claim.py reply rewriting found by the audit
status: active
date: 2026-12-20
implements: [D006, D018]
depends_on: [T021, T022]
tests: ["tests/test_public.py::TestBroadcastFixes::test_keeps_metadata", "tests/test_public.py::TestBroadcastFixes::test_every_tool_call", "tests/test_public.py::TestBroadcastFixes::test_malformed_arguments_unchanged", "tests/test_public.py::TestBroadcastFixes::test_history_hiding_parses_json"]
verified: {"T021": "80bbff2bd0", "T022": "3cbc53d901", "D006": "fa1987b756", "D018": "255a3f7bdd"}
---

## Goal
Samuel: "work on all this fix", on the 20 Dec audit of SDMAS against D004 to D018. broadcast keeps RoboTalk's reply class and diagnostics, addresses every communicate call in a reply and leaves malformed arguments alone. Recipient hiding edits only the JSON args of a communicate history line.

## Tests
- test_keeps_metadata: a rewritten reply keeps its class, reasoning_text and parser_recovery.
- test_every_tool_call: two communicate calls in one reply both get the partner.
- test_malformed_arguments_unchanged: non-object arguments, falsy or not, return the reply unchanged.
- test_history_hiding_parses_json: only the "to" key of the args JSON is removed; message text and non-JSON lines are untouched.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the audit findings against the implemented decisions and the tasks it depends on. Tests named before the fix was committed. (against T021@80bbff, T022@3cbc53, D006@fa1987, D018@255a3f)
