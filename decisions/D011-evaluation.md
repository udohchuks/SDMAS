---
id: D011
title: Compare prompted and trained teams on paired scenes
status: accepted
date: 2026-12-20
depends_on: [D009, D010]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D009": "237d233b7a", "D010": "269e0e5efb"}
approval: "i approve all except the training yet"
approved_fp: "fc231231cf"
---

## Decision
Use identical held-out scenes, budgets and board rules. Record error-free success and handoff quality. Label SFT-only runs if RL is unaffordable.

## Why
Distinguish team progress from improved tool syntax. See METHODOLOGY.md.

## Rules out
Using test outcomes for checkpoint selection.

## Verification log

- 2026-12-20 by Codex: Paired evaluation covers both SFT-only and RL checkpoints without requiring RL. (against D009@108c37, D010@4a639f)
- 2026-12-20 approved by Samuel: "use the decisions the other model listed"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start"
- 2026-12-20 by Claude: Paired evaluation unaffected by D009's dependency change; still covers SFT-only and RL checkpoints. (against D009@237d23, D010@269e0e)
- 2026-12-20 by Claude: Reset to proposed. The earlier acceptance was recorded in error. Samuel's message at 15:58 UTC approved only D006 to D008. Waits for Samuel's yes.
- 2026-12-20 approved by Samuel: "i approve all except the training yet"
- 2026-12-20 source: Samuel's thread message 2026-12-20 17:47 UTC, replying to the request to approve D009 to D012. "except the training" means no training run and no spending yet.
