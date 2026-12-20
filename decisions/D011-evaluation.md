---
id: D011
title: Compare prompted and trained teams on paired scenes
status: proposed
date: 2026-12-20
depends_on: [D009, D010]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D009": "108c371013", "D010": "4a639fc427"}
---

## Decision
Use identical held-out scenes, budgets and board rules. Record error-free success and handoff quality. Label SFT-only runs if RL is unaffordable.

## Why
Distinguish team progress from improved tool syntax. See METHODOLOGY.md.

## Rules out
Using test outcomes for checkpoint selection.

## Verification log

- 2026-12-20 by Codex: Paired evaluation covers both SFT-only and RL checkpoints without requiring RL. (against D009@108c37, D010@4a639f)
