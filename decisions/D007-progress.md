---
id: D007
title: Verify progress from simulator events
status: accepted
date: 2026-12-20
depends_on: [D004]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D004": "478e9f7247"}
approval: "you have my approval from 6 - 8, JUst work on everything needed before training"
approved_fp: "86eb7af27e"
---

## Decision
Track historical milestones once and persistent conditions by current state. Verify enabling actions from committed changes where observable.

## Why
Useful handoffs can precede a failed job. See METHODOLOGY.md.

## Rules out
External judges and mandatory messages.

## Verification log

- 2026-12-20 by Codex: Milestones consume native events without changing the baseline. (against D004@478e9f)
- 2026-12-20 approved by Samuel: "use the decisions the other model listed"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start"
- 2026-12-20 approved by Samuel: "you have my approval from 6 - 8, JUst work on everything needed before training"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:58 UTC. The earlier quote "use the decisions the other model listed" is kept for history.
