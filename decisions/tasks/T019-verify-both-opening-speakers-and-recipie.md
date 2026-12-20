---
id: T019
title: Verify both opening speakers and recipient prompt visibility
status: active
date: 2026-12-20
implements: [D005, D008, D018]
depends_on: [T005, T018]
tests: ["tests/test_delivery.py::TestDelivery::test_both_speakers", "tests/test_delivery.py::TestDelivery::test_visibility", "tests/test_delivery.py::TestDelivery::test_training_mask", "tests/test_delivery.py::TestDelivery::test_simultaneous"]
assignee: "Codex"
verified: {"T005": "b6a4dacf88", "T018": "9ad085abfb", "D005": "bdd9bd4601", "D008": "25a0751b12", "D018": "255a3f7bdd"}
---

## Goal
Verify no-ack claims in both directions. Run a counterbalanced diagnostic using the pinned private prompt and vLLM client. Keep synthetic probes out of training and benchmark metrics.

## Tests
- test_both_speakers alternates the first sender across paired probes for both objects.
- test_visibility checks the exact claim in the recipient request only after delivery.
- test_training_mask verifies that partner text is context and only the recipient action is targeted.
- test_simultaneous distinguishes simultaneous messages from a single initiator.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Read D005, D008, D018 and T005, T018. Check bidirectional delivery and supervision without assigning a permanent opener. (against T005@b6a4da, T018@9ad085, D005@bdd9bd, D008@25a075, D018@255a3f)
