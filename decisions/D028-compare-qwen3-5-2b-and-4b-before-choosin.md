---
id: D028
title: Compare Qwen3.5 2B and 4B before choosing the model to train
status: accepted
date: 2026-12-22
depends_on: [D011, D014, D022, D023, D024, D026, D027]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D011": "60073ea7ed", "D014": "35d428195a", "D022": "13f9083c9c", "D023": "cadb02d113", "D024": "b7646a39e9", "D026": "9de56a8322", "D027": "f8f56a4e81"}
approval: "go ahead with all"
approved_fp: "1cf4b77038"
---

## Decision
Play the same 14 near-finish starts, 8 attempts each, same seeds, with untrained Qwen3.5-2B and Qwen3.5-4B, first plain, then hinted at level 2 from each model's own failed attempts. Both use the prompt and server of D024, D026 and D027.
The 2B plain run is the new baseline. The three prompt and server changes arrive together, so the run log credits any gain to all three, not to one.
Report the result before a model is chosen for training.

## Why
Hints gave the 2B model no gain: 7 of 103 against 8 of 112. A larger model may follow facts and hints better. It must be known before we pay for training.

## Rules out
Choosing the model on a test task. Giving one model more attempts or another prompt.

## Verification log
- 2026-12-22 by Claude: Merged with the drafts Samuel approved together. D026 covers the valid call rule, D025 uses the 10 percent limit. (against D011@60073e, D014@35d428, D022@13f908, D023@cadb02, D024@961fee, D026@fd91b3, D027@f8f56a)
- 2026-12-22 approved by Samuel: "go ahead with all"
- 2026-12-22 by Claude: Read against the D024 edit: a plan may list a move that is already done. Nothing here depends on that rule. The stored counts of usable moves name the rule they used. (against D011@60073e, D014@35d428, D022@13f908, D023@cadb02, D024@b7646a, D026@9de56a, D027@f8f56a)
