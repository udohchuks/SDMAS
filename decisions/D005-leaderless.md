---
id: D005
title: Remove assigned leadership in the SDMAS mode
status: accepted
date: 2026-12-20
depends_on: [D004]
supersedes: []
scope: []
forbid: []
require: []
approval: "go ahead with 5"
approved_fp: "91507f17bc"
verified: {"D004": "478e9f7247"}
---

## Decision
Give both robots the same goal and equivalent tools. Remove the coordinator role and mandatory opening exchange in prompts and validation while preserving the native mode, joint tick checks and sequential skill execution.

## Why
Allow either robot to initiate work or cooperate silently. See METHODOLOGY.md.

## Rules out
Changing resource constraints or requiring a leader.

## Verification log

- 2026-12-20 approved by Samuel: "go ahead with 5"
- 2026-12-20 by Codex: Native replay remains a prerequisite. Leadership changes are confined to a separate mode. (against D004@478e9f)
