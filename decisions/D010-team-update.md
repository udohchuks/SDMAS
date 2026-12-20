---
id: D010
title: Alternate supervised training and cooperative updates
status: accepted
date: 2026-12-20
depends_on: [D003, D009]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D003": "c18879a0f4", "D009": "237d233b7a"}
approval: "i approve all except the training yet"
approved_fp: "1914dddd41"
---

## Decision
Follow SFT with fresh grouped attempts if affordable. Use one shared advantage per team with progress and bounded efficiency costs on success.

## Why
Improve team outcomes within the pilot budget. See METHODOLOGY.md.

## Rules out
Stored SFT traces as on-policy samples or a separate critic.

## Verification log

- 2026-12-20 by Codex: Fresh team attempts follow SFT and keep the shared s3 advantage. (against D003@c18879, D009@108c37)
- 2026-12-20 approved by Samuel: "use the decisions the other model listed"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start"
- 2026-12-20 by Claude: D009 only changed its dependency from D002 to D001; SFT-then-s3 order and shared advantage still fit D003 and D009. (against D003@c18879, D009@237d23)
- 2026-12-20 by Claude: Reset to proposed. The earlier acceptance was recorded in error. Samuel's message at 15:58 UTC approved only D006 to D008. Waits for Samuel's yes.
- 2026-12-20 approved by Samuel: "i approve all except the training yet"
- 2026-12-20 source: Samuel's thread message 2026-12-20 17:47 UTC, replying to the request to approve D009 to D012. "except the training" means no training run and no spending yet.
