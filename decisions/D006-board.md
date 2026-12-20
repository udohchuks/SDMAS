---
id: D006
title: Use a public board with optional reads
status: proposed
date: 2026-12-20
depends_on: [D005]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D005": "bdd9bd4601"}
---

## Decision
Commit public posts at tick boundaries. Notify agents of unread counts and let each read once per tick without advancing the world. Preserve explicit scheduler releases.

## Why
Keep message consumption under agent control. See METHODOLOGY.md.

## Rules out
Private channels and automatic text injection.

## Verification log

- 2026-12-20 by Codex: Optional reading imposes no compulsory opening or leader. (against D005@bdd9bd)
