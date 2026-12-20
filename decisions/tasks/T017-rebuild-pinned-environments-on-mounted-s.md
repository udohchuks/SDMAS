---
id: T017
title: Rebuild pinned environments on mounted storage and validate reuse
status: active
date: 2026-12-20
implements: [D017]
depends_on: [T011]
tests: ["tests/test_persistent.py::TestPersistent::test_mount_guard", "tests/test_persistent.py::TestPersistent::test_fresh", "tests/test_persistent.py::TestPersistent::test_reuse", "tests/test_persistent.py::TestPersistent::test_partial", "tests/test_persistent.py::TestPersistent::test_health"]
assignee: "Codex"
verified: {"T011": "997cfa09be", "D017": "8045e6e14e"}
---

## Goal
Bootstrap only on a mounted /workspace. Preserve pinned dependencies and datasets, reject conflicting paths, verify a warm start and test the served model.

## Tests
- test_mount_guard rejects ephemeral storage before writes.
- test_fresh checks pinned checkout, model, isolated environments and split.
- test_reuse skips downloads for verified versions.
- test_partial rejects a conflicting checkout or incomplete cache.
- test_health verifies model identity and image tool-call behavior.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Codex
- 2026-12-20 by Codex: Read D017, D014, D004 and T011. Verify a real mount and isolate code, pinned versions and runtime checks. (against T011@997cfa, D017@8045e6)
