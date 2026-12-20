---
id: T023
title: Fix training-data extraction found by the audit
status: active
date: 2026-12-20
implements: [D005, D006, D007, D008, D009]
depends_on: [T003, T005, T014, T015, T019, T022]
tests: ["tests/test_extract.py::TestAuditFixes::test_silent_trace_accepted", "tests/test_extract.py::TestAuditFixes::test_overlap_keeps_milestone", "tests/test_extract.py::TestAuditFixes::test_prefix_rejects_protocol_error", "tests/test_extract.py::TestAuditFixes::test_view_shows_read_posts_only", "tests/test_extract.py::TestAuditFixes::test_units_feed_sampler", "tests/test_progress.py::TestAuditFixes::test_message_earns_no_credit", "tests/test_progress.py::TestAuditFixes::test_handoff_past_own_failure"]
verified: {"T003": "7976f0e880", "T005": "b6a4dacf88", "T014": "90f7e4ca30", "T015": "f98f6adb62", "T019": "bbdb68b429", "T022": "3cbc53d901", "D005": "bdd9bd4601", "D006": "fa1987b756", "D007": "3abb93997e", "D008": "25a0751b12", "D009": "237d233b7a"}
---

## Goal
Samuel: "work on all this fix", on the 20 Dec audit of SDMAS against D004 to D018. Make progress.py and extract.py follow the accepted decisions: no forced opening exchange (D005), posts seen only when read (D006), credit only for the physical call that made a condition true (D007), clean prefixes with no conflict or protocol error and no lost milestone (D008), units the sampler can read (D009).

## Tests
- test_silent_trace_accepted: a trace whose first physical action has no message before it replays without the opening-exchange error.
- test_overlap_keeps_milestone: lemon_retrieved, earned by a handoff target, is listed on that handoff unit.
- test_prefix_rejects_protocol_error: a prefix with a release protocol error is not clean; the fixed trace is.
- test_view_shows_read_posts_only: a robot's view holds a post only after it read it, whatever recipient was stored.
- test_units_feed_sampler: each unit has id, milestones and views, and Sampler draws from them.
- test_message_earns_no_credit: a communicate call earns no milestone that already held.
- test_handoff_past_own_failure: when k's own later step fails first, the partner step that needed k is still found.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the audit findings against the implemented decisions and the tasks it depends on. Tests named before the fix was committed. (against T003@7976f0, T005@b6a4da, T014@90f7e4, T015@f98f6a, T019@bbdb68, T022@3cbc53, D005@bdd9bd, D006@fa1987, D007@3abb93, D008@25a075, D009@237d23)
