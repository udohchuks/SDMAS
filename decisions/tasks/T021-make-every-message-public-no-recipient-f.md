---
id: T021
title: Make every message public: no recipient field, broadcast to all robots
status: active
date: 2026-12-20
implements: [D018]
depends_on: [T020]
tests: ["tests/test_public.py::TestPublic::test_schema_has_no_recipient", "tests/test_public.py::TestPublic::test_broadcast_fills_partner", "tests/test_public.py::TestPublic::test_prompt_says_public", "tests/test_public.py::TestPublic::test_no_text_injection", "tests/test_public.py::TestPublic::test_history_has_no_recipient", "tests/test_public.py::TestPublic::test_other_tools_unchanged"]
verified: {"T020": "9eac42b747", "D018": "255a3f7bdd"}
---

## Goal
Samuel: "the message is a public ... there is nothing like to". The model sees communicate with only message and releases. SDMAS then addresses each post to every other robot before RoboTalk delivers it, so no claim is lost to a wrong recipient.

## Tests
- test_schema_has_no_recipient: the communicate schema sent to the model has no `to` property and does not require it.
- test_broadcast_fills_partner: a reply with no `to`, with `to` naming the sender, or with `to` naming the partner, all reach RoboTalk addressed to the partner.
- test_prompt_says_public: the system prompt says messages go to a public board and no longer says "send messages only to".
- test_no_text_injection: a partner's "I will" post in the history is never turned into an injected reminder.
- test_history_has_no_recipient: communicate lines in the history the model reads carry no `to`; other tools keep their arguments.
- test_other_tools_unchanged: replies that call other tools, are not tool calls, have no known actor or have non-object arguments pass through unchanged.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read D018 and T020. Samuel's 21:05 message makes every post public; tests named before code. (against T020@d57379, D018@255a3f)
- 2026-12-20 by Claude (SDMAS session): Added test_history_has_no_recipient after a review found the history still showed to. (against T020@d57379, D018@255a3f)
- 2026-12-20 by Claude (SDMAS session): Re-read after T020's test rename; tests unchanged in intent except no reminder. (against T020@9eac42, D018@255a3f)
