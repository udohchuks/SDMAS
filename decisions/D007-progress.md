---
id: D007
title: Verify progress from simulator events
status: proposed
date: 2026-12-20
depends_on: [D004]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D004": "478e9f7247"}
---

## Decision
Track historical milestones once and persistent conditions by current state. Verify enabling actions from committed changes where observable.

## Why
Useful handoffs can precede a failed job. See METHODOLOGY.md.

## Rules out
External judges and mandatory messages.

## Verification log

- 2026-12-20 by Codex: Milestones consume native events without changing the baseline. (against D004@478e9f)
