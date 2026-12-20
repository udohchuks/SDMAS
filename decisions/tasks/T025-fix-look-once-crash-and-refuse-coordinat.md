---
id: T025
title: Fix look-once crash and refuse coordinator mode
status: active
date: 2026-12-20
implements: [D005, D015, D016]
depends_on: [T012, T013]
tests: ["tests/test_look_once.py::TestAuditFixes::test_last_message_is_user", "tests/test_look_once.py::TestAuditFixes::test_full_mode_rejected"]
verified: {"T012": "093753c0c8", "T013": "2d2a19ffb8", "D005": "bdd9bd4601", "D015": "ff0a1652b6", "D016": "ba5d76b9c3"}
---

## Goal
Samuel: "work on all this fix", on the 20 Dec audit of SDMAS against D004 to D018. look_once.adapt works when the last message is the user turn. look_once.py and agree.py refuse RoboTalk's coordinator-led full mode and default to intermediate, the mode their benchmarks used.

## Tests
- test_last_message_is_user: pictures are capped and the act-now line is added when no assistant message follows the user turn; a prompt with no user turn is returned unchanged.
- test_full_mode_rejected: both spellings of --communication-mode full raise; no mode adds intermediate; another mode is kept.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the audit findings against the implemented decisions and the tasks it depends on. Tests named before the fix was committed. (against T012@093753, T013@2d2a19, D005@bdd9bd, D015@ff0a16, D016@ba5d76)
