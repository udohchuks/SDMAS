---
id: D002
title: No looped transformers
status: rejected
date: 2026-12-20
depends_on: [D001]
supersedes: []
scope: ["**/*.py", "**/*.yaml", "**/*.yml", "**/*.json", "**/*.toml"]
forbid: ["(?i)loop(ed)?[_ -]?transformer"]
require: []
approval: "no loop transformer"
approved_fp: "aadefe56de"
verified: {"D001": "4e99d0f178"}
---

## Decision
Exclude looped transformers from the candidate model pool.

## Why
Samuel, project thread 2026-12-20: "no loop transformer".

## Rules out
Any looped-transformer architecture or checkpoint.

## Verification log

- 2026-12-20 approved by Samuel: "no loop transformer"
- 2026-12-20 by Claude: Initial link: no-looped-transformer rule is consistent with VLM-only pool (against D001@4e99d0)
- 2026-12-20 rejected on Samuel's instruction; source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start". It was a one-model filter, not a project decision.
