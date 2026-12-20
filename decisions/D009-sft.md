---
id: D009
title: Train a shared adapter with adaptive replay
status: accepted
date: 2026-12-20
depends_on: ["D001", "D008"]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D001": "4e99d0f178", "D008": "25a0751b12"}
approval: "i approve all except the training yet"
approved_fp: "4752230501"
---

## Decision
Train a shared LoRA adapter on partial and complete examples. Initially mix 80% mastery-based draws with 20% uniform replay.

## Why
Focus on missed opportunities while revisiting earlier skills. See METHODOLOGY.md.

## Rules out
Counting unreachable milestones as failures.

## Verification log

- 2026-12-20 by Codex: The adapter uses eligible visual models and verified local targets. (against D002@466493, D008@25a075)
- 2026-12-20 by Claude: D002 rejected; D009 now rests on D001 (VLM candidates) and D008. Adapter text unchanged and consistent with both. (against D001@4e99d0, D008@25a075)
- 2026-12-20 approved by Samuel: "use the decisions the other model listed"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start"
- 2026-12-20 by Claude: Reset to proposed. The earlier acceptance was recorded in error. Samuel's message at 15:58 UTC approved only D006 to D008. Waits for Samuel's yes.
- 2026-12-20 approved by Samuel: "i approve all except the training yet"
- 2026-12-20 source: Samuel's thread message 2026-12-20 17:47 UTC, replying to the request to approve D009 to D012. "except the training" means no training run and no spending yet.
