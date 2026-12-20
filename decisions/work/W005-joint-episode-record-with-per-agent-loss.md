---
id: W005
title: Joint episode record with per-agent loss masks
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T005]
files: ["extract.py", "tests/test_extract.py"]
depends_on: [W003]
verified: {"W003": "1f78c25aeb", "T005": "b6a4dacf88"}
test_result: "7/7 pass (pytest)"
tested_fp: "508991eb39"
---

## Work
extract.record replays an episode once and stores its steps once, with verified units (complete, handoff, milestone) as tick ranges and per-agent target indices. extract.local_view, extract.example and extract.dedupe build each robot's masked view.

## How it closes the tasks
T005: a failed episode keeps the door-to-lemon handoff and the lemon placement, the rejected call is in no view or target, a clean success is one full unit, and records are identical across runs.

## Open issues
The bundled RoboTalk fixture breaks the release protocol at step 9, so it is not a complete success; the test names the key to get a clean one. Recovery and prevention views (hint-guided retries) are not built yet. Local views are symbolic: no images or tool results yet.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read T005, T003 and W003. Ran the seven extraction tests. (against W003@1f78c2, T005@b6a4da; tests 7/7 pass (pytest))
