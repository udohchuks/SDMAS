---
id: D006
title: Use a public board with optional reads
status: accepted
date: 2026-12-20
depends_on: [D005]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D005": "bdd9bd4601"}
approval: "you have my approval from 6 - 8, JUst work on everything needed before training"
approved_fp: "989002767f"
---

## Decision
Commit public posts at tick boundaries. Notify agents of unread counts and let each read once per tick without advancing the world. Preserve explicit scheduler releases.

## Why
Keep message consumption under agent control. See METHODOLOGY.md.

## Rules out
Private channels and automatic text injection.

## Verification log

- 2026-12-20 by Codex: Optional reading imposes no compulsory opening or leader. (against D005@bdd9bd)
- 2026-12-20 approved by Samuel: "use the decisions the other model listed"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start"
- 2026-12-20 approved by Samuel: "you have my approval from 6 - 8, JUst work on everything needed before training"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:58 UTC. The earlier quote "use the decisions the other model listed" is kept for history.
