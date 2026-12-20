---
id: T012
title: Look-once wrapper for the prompted model
status: active
date: 2026-12-20
implements: [D015]
depends_on: [T011]
tests: ["tests/test_look_once.py::TestLookOnce::test_rule_added", "tests/test_look_once.py::TestLookOnce::test_no_look_after_pictures", "tests/test_look_once.py::TestLookOnce::test_look_allowed_without_pictures", "tests/test_look_once.py::TestLookOnce::test_picture_cap", "tests/test_look_once.py::TestLookOnce::test_input_unchanged"]
assignee: "Claude (SDMAS session)"
verified: {"T011": "997cfa09be", "D015": "ff0a1652b6"}
---

## Goal
`look_once.adapt(feature)` changes one RoboTalk request before it reaches vLLM, and `look_once.py` runs RoboTalk's live evaluation with it.

## Tests
- test_rule_added: the system message gains the look-once rule; the rest of the text is kept.
- test_no_look_after_pictures: when the turn has pictures, get_image is gone from the tools and the user turn says to act now.
- test_look_allowed_without_pictures: with no pictures, get_image stays offered.
- test_picture_cap: more than 3 pictures are cut to 3, with matching image slots.
- test_input_unchanged: the original request is not changed in place.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Each D015 rule has a test: prompt rule, no look after pictures, 3-picture cap. (against T011@87ad1d, D015@ff0a16)
- 2026-12-20 by Claude (SDMAS session): T011 change is server settings only; look-once tests unaffected. (against T011@997cfa, D015@ff0a16)
