---
id: D010
title: Alternate supervised training and cooperative updates
status: proposed
date: 2026-12-20
depends_on: [D003, D009]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D003": "c18879a0f4", "D009": "108c371013"}
---

## Decision
Follow SFT with fresh grouped attempts if affordable. Use one shared advantage per team with progress and bounded efficiency costs on success.

## Why
Improve team outcomes within the pilot budget. See METHODOLOGY.md.

## Rules out
Stored SFT traces as on-policy samples or a separate critic.

## Verification log

- 2026-12-20 by Codex: Fresh team attempts follow SFT and keep the shared s3 advantage. (against D003@c18879, D009@108c37)
