---
id: W017
title: Reuse recorded state for partial episode verification
status: done
date: 2026-12-20
agent: Codex
closes: [T015]
files: ["progress.py", "extract.py", "tests/test_reuse.py"]
depends_on: [W016]
verified: {"W016": "f4a005a808", "T015": "f98f6adb62"}
test_result: "3/3 pass (pytest)"
tested_fp: "1f5a4f1243"
---

## Work
extract.record uses progress.recorded_trail for both handoffs and milestones. Each counterfactual and prefix still gets an independent replay.

## How it closes the tasks
T015 compares canonical records from W016 for three fixtures. The partial fixture takes 9 validator runs instead of 11. A local median over five batches of five calls dropped from 74.6 to 62.1 ms per record.

## Open issues
This measures CPU extraction only. GPU savings are unmeasured.

## Verification log

- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W017 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W016@f4a005, T015@f98f6a; tests 3/3 pass (pytest))
