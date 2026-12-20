---
id: T018
title: Run nonblocking claims in a separate live prompt mode
status: active
date: 2026-12-20
implements: [D018]
depends_on: [T013, T001]
tests: ["tests/test_claim.py::TestClaim::test_claim_rule", "tests/test_claim.py::TestClaim::test_mode", "tests/test_claim.py::TestClaim::test_no_reply", "tests/test_claim.py::TestClaim::test_contention"]
assignee: "Codex"
verified: {"T013": "2d2a19ffb8", "T001": "ba63490388", "D018": "255a3f7bdd"}
---

## Goal
Provide a separate live entry point for D018 with look-once and no mandatory opening exchange. Preserve earlier benchmark arms and resource rules.

## Tests
- test_claim_rule verifies concrete claim guidance, immediate action and no agreement prompt.
- test_mode selects a leaderless profile and prevents accidental full-mode openings.
- test_no_reply verifies that a claim can be followed by a physical action without a reply.
- test_contention preserves shared-resource protection.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Read D018, T001 and T013. Preserve the old paired arms while allowing immediate action after a claim. (against T013@2d2a19, T001@ba6349, D018@255a3f)
