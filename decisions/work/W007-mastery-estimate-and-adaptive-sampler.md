---
id: W007
title: Mastery estimate and adaptive sampler
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T007]
files: ["sampler.py", "tests/test_sampler.py"]
depends_on: [W005]
verified: {"W005": "8d7e907d52", "T007": "0818b628d2"}
test_result: "7/7 pass (pytest)"
tested_fp: "12bf2bcbbc"
---

## Work
sampler.mastery gives smoothed per-milestone mastery and skips unreachable milestones. sampler.Sampler draws one unit per draw: 80% by 1 - p, 20% uniform, then one eligible view. Every draw is logged and seeded.

## How it closes the tasks
T007: the smoothing, the unreachable rule, the 80/20 mix, the 1 - p weighting, one unit per draw, the empty-buffer stop and the log all pass on fixtures.

## Open issues
Works on unit dicts with milestones and views. Turning W005 records into these units, and logging supervised tokens, is done when collection data exists.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read the task and its decision. Ran its tests. (against W005@8d7e90, T007@0818b6; tests 7/7 pass (pytest))
