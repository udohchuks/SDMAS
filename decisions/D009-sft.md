---
id: D009
title: Train a shared adapter with adaptive replay
status: proposed
date: 2026-12-20
depends_on: [D002, D008]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D002": "46649329bd", "D008": "25a0751b12"}
---

## Decision
Train a shared LoRA adapter on partial and complete examples. Initially mix 80% mastery-based draws with 20% uniform replay.

## Why
Focus on missed opportunities while revisiting earlier skills. See METHODOLOGY.md.

## Rules out
Counting unreachable milestones as failures.

## Verification log

- 2026-12-20 by Codex: The adapter uses eligible visual models and verified local targets. (against D002@466493, D008@25a075)
