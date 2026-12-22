---
id: T035
title: Clear facts, one plan line and a forced tool call
status: active
date: 2026-12-22
implements: [D024, D026, D027, D028]
depends_on: [T033, T034]
tests: ["tests/test_turn_form.py::TestTurnForm::test_names_line_links_ids_to_types", "tests/test_turn_form.py::TestTurnForm::test_facts_never_give_the_partners_place", "tests/test_turn_form.py::TestTurnForm::test_plan_form", "tests/test_turn_form.py::TestTurnForm::test_call_form_needs_required_arguments_and_limits_no_choice", "tests/test_turn_form.py::TestTurnForm::test_every_offered_tool_can_be_called_and_ends_in_time", "tests/test_turn_form.py::TestTurnForm::test_every_request_carries_the_form", "tests/test_turn_form.py::TestTurnForm::test_prompt_asks_for_the_plan_without_an_answer", "tests/test_turn_form.py::TestTurnForm::test_plan_is_stored_and_trained", "tests/test_turn_form.py::TestTurnForm::test_both_models_get_the_same_server_settings"]
verified: {"T033": "ad8b4fe48b", "T034": "a63edb739b", "D024": "b7646a39e9", "D026": "9de56a8322", "D027": "f8f56a4e81", "D028": "35beef7b73"}
---

## Goal
Give each robot its own state and the fixture names (D027), ask for one plan line (D024), and make the server end every reply in a tool call (D026), the same for both models (D028).

## Tests
- names_line, facts_never: IDs are linked to types, and the partner's place stays out.
- plan_form, prompt_asks: at most 3 steps in the fixed form, and the request shows no answer.
- call_form, every_offered_tool: only the form is held. Wrong objects still pass to the rules engine. Every tool can be written, and a post ends before the token limit.
- every_request: each chat request with tools carries the form, with real marker tokens.
- plan_is_stored: the plan is saved with the reply and written into the training target.
- both_models: the server settings differ only in the model name.

## Done when
The listed tests pass, both real models return a plan and a call under the form, and a work record closes this task.

## Verification log

- 2026-12-22 by Claude: Checked against D024, D026, D027, D028, T033 and T034. (against T033@ad8b4f, T034@a63edb, D024@961fee, D026@fd91b3, D027@f8f56a, D028@a3ac4a)
- 2026-12-22 by Claude: Read against the D024 edit: a plan may list a move that is already done. Nothing here depends on that rule. (against T033@ad8b4f, T034@a63edb, D024@b7646a, D026@9de56a, D027@f8f56a, D028@35beef)
