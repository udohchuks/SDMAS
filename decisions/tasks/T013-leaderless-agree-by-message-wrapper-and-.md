---
id: T013
title: Leaderless agree-by-message wrapper and tool-call scoring
status: active
date: 2026-12-20
implements: [D016]
depends_on: [T012]
tests: ["tests/test_agree.py::TestAgree::test_agree_rule_added", "tests/test_agree.py::TestAgree::test_keeps_look_once", "tests/test_agree.py::TestAgree::test_rule_names_no_leader", "tests/test_agree.py::TestAgree::test_tool_quality_counts", "tests/test_agree.py::TestAgree::test_tool_quality_parse_failures"]
assignee: "Claude (SDMAS session)"
verified: {"T012": "093753c0c8", "D016": "ba5d76b9c3"}
---

## Goal
`agree.py` runs RoboTalk's leaderless mode with the look-once wrapper plus an agree-by-message rule, and `agree.tool_quality(records)` scores how well the model calls tools.

## Tests
- test_agree_rule_added: the system message gains the agree-by-message rule.
- test_keeps_look_once: the look-once changes still apply (rule, no get_image after pictures).
- test_rule_names_no_leader: the rule never names a coordinator, leader or phase.
- test_tool_quality_counts: counts replies, valid tool calls, physical actions proposed and accepted, and the top rejection causes per tool.
- test_tool_quality_parse_failures: a reply with no parsable tool call counts as invalid, not as a rejected action.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): One test per D016 rule plus the two scoring rules. (against T012@093753, D016@ba5d76)
