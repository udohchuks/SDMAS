---
id: T021
title: Make every message public: no recipient field, broadcast to all robots
status: active
date: 2026-12-20
implements: [D018]
depends_on: [T020]
tests: ["tests/test_public.py::TestPublic::test_schema_has_no_recipient", "tests/test_public.py::TestPublic::test_broadcast_fills_partner", "tests/test_public.py::TestPublic::test_prompt_says_public", "tests/test_public.py::TestPublic::test_reminder_any_recipient", "tests/test_public.py::TestPublic::test_other_tools_unchanged"]
verified: {"T020": "d57379ccd3", "D018": "255a3f7bdd"}
---

## Goal
Samuel: "the message is a public ... there is nothing like to". The model sees communicate with only message and releases. SDMAS then addresses each post to every other robot before RoboTalk delivers it, so no claim is lost to a wrong recipient.

## Tests
- test_schema_has_no_recipient: the communicate schema sent to the model has no `to` property and does not require it.
- test_broadcast_fills_partner: a reply with no `to`, with `to` naming the sender, or with `to` naming the partner, all reach RoboTalk addressed to the partner.
- test_prompt_says_public: the system prompt says messages go to a public board and no longer says "send messages only to".
- test_reminder_any_recipient: a partner's "I will" claim triggers the reminder whatever its stored `to` is.
- test_other_tools_unchanged: replies that call other tools, or are not tool calls, pass through unchanged.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read D018 and T020. Samuel's 21:05 message makes every post public; tests named before code. (against T020@d57379, D018@255a3f)
