---
id: T005
title: Joint episode record with per-agent loss masks
status: active
date: 2026-12-20
implements: [D008]
depends_on: [T003]
tests: ["tests/test_extract.py::TestExtract::test_one_joint_record", "tests/test_extract.py::TestExtract::test_local_view_private", "tests/test_extract.py::TestExtract::test_no_future_leak", "tests/test_extract.py::TestExtract::test_failed_episode_keeps_handoff", "tests/test_extract.py::TestExtract::test_complete_success_single_unit", "tests/test_extract.py::TestExtract::test_targets_assigned_once", "tests/test_extract.py::TestExtract::test_dedup_and_reproducible"]
assignee: "Claude (SDMAS session)"
verified: {"T003": "7976f0e880", "D008": "25a0751b12"}
---

## Goal
Turn one replayed episode into one joint record: steps stored once, verified units indexed by tick range with per-agent target masks. Build each robot's local view and its masked training example from a unit.

## Tests
- test_one_joint_record: steps are stored once; units hold only indices and tick ranges.
- test_local_view_private: a robot's view holds its own steps and its partner's messages, never the partner's actions or images.
- test_no_future_leak: a message appears only from the tick after it was sent, and an example stops at its unit's last tick.
- test_failed_episode_keeps_handoff: a failed episode keeps the door-to-lemon handoff; the rejected call is in no view and no target.
- test_complete_success_single_unit: an error-free success gives one full unit covering every own step; a release-protocol breach is not a complete success.
- test_targets_assigned_once: no step is a target in two units.
- test_dedup_and_reproducible: the same episode twice gives one record, and the record's JSON is identical across runs.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D008: one joint trace, agent-local masks, clean replay, no duplicated targets, no privileged hints. Depends on T003 for verified handoffs and milestones. (against T003@7976f0, D008@25a075)
- 2026-12-20 by Claude (SDMAS session): Success test now also requires the release protocol to hold; checked against D008. (against T003@7976f0, D008@25a075)
