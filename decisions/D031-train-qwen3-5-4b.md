---
id: D031
title: Train Qwen3.5-4B
status: accepted
date: 2026-12-22
depends_on: [D010, D028]
supersedes: []
scope: []
forbid: []
require: []
approval: "yes to the other 2"
approved_fp: "b8ea33bcdf"
verified: {"D010": "269e0e5efb", "D028": "35beef7b73"}
---

## Decision
The model we train is Qwen3.5-4B. The untrained 4B plain run of D028 is its baseline.

## Why
Same starts and seeds, plain: the 4B finished 47 of 112 (28 clean) and the 2B 19 (3 clean). The 4B has a clean finish in every practised task, so D020 lets it train. The 2B has none in alcohol.

## Rules out
Comparing the trained 4B with an untrained 2B.

## Verification log

- 2026-12-22 approved by Samuel: "yes to the other 2"
- 2026-12-22 by Claude: Samuel's yes covers training the 4B and the push. The plan filter is still open. (against D010@269e0e, D028@a3ac4a)
- 2026-12-22 by Claude: Read against the D024 edit: a plan may list a move that is already done. Nothing here depends on that rule. (against D010@269e0e, D028@35beef)
