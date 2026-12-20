---
id: W006
title: Frozen 5-1-3 task split
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T006]
files: ["split.py", "tests/test_split.py", "splits/sdmas_5_1_3.json"]
depends_on: [W001]
verified: {"W001": "5c489f918f", "T006": "fd5d0e46a1"}
test_result: "4/4 pass (pytest)"
tested_fp: "e0724d295a"
---

## Work
split.lengths counts physical skills in each verified spec's example solution. split.thirds ranks and cuts. split.freeze draws with seed 20261220. splits/sdmas_5_1_3.json is the frozen manifest.

## How it closes the tasks
T006: train lemon_seasoning_fish, add_sugar_cubes (easy), alcohol_serving_prep, veggie_dip_prep (intermediate), serve_steak (hard); development prepare_coffee; test cluster_items_for_clearing, distribute_chicken, serve_meal_juice. No overlap.

## Open issues
D012 says "the pinned dataset"; the length comes from the example solution in the pinned code's task specs instead, which needs no download. Lengths run 4 to 16 physical skills.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read T006, D012 and W001. Ran the four split tests; manifest regenerated and matches. (against W001@5c489f, T006@fd5d0e; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): split.py records the given seed (T026). The frozen manifest used the default seed and is unchanged. (against W001@5c489f, T006@fd5d0e; tests 4/4 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked split.py after T026: freeze() records the passed seed argument; frozen manifest unchanged. (against W001@5c489f, T006@fd5d0e; tests 4/4 pass (pytest))
