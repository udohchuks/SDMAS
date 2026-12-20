---
id: T020
title: Clarify teammate roles and useful progress messages
status: active
date: 2026-12-20
implements: [D018]
depends_on: [T018, T019]
tests: ["tests/test_team_prompt.py::TestTeamPrompt::test_identity", "tests/test_team_prompt.py::TestTeamPrompt::test_updates", "tests/test_team_prompt.py::TestTeamPrompt::test_complement", "tests/test_team_prompt.py::TestTeamPrompt::test_probe_identity", "tests/test_team_prompt.py::TestTeamPrompt::test_no_claim_injection"]
assignee: "Codex"
verified: {"T018": "9ad085abfb", "T019": "bbdb68b429", "D018": "255a3f7bdd"}
---

## Goal
Clarify the shared objective, sender and recipient IDs, complementary work and follow-up messages. Preserve nonblocking actions. Match the delivery diagnostic to live agent identity.

## Tests
- test_identity verifies that either robot sees itself and the correct recipient.
- test_updates checks claim, progress, blockers and release guidance without repetition.
- test_complement checks guidance to take remaining work without acknowledgement or task-specific answers.
- test_probe_identity checks the actual recipient in the diagnostic system prompt.

- test_no_claim_injection checks that no teammate claim or nudge is injected into the prompt (D006 rules out automatic text injection; T022 removed the reminder).

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Reviewed D018, T018 and T019. Only clarify the prompt and pass the same agent ID in the diagnostic. No forced opening. (against T018@9ad085, T019@bbdb68, D018@255a3f)
- 2026-12-20 by Codex: Added coverage of latest incoming intent before incorporating the successful reminder wording. (against T018@9ad085, T019@bbdb68, D018@255a3f)
