---
id: D008
title: Extract verified partial and complete experience
status: accepted
date: 2026-12-20
depends_on: [D006, D007]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D006": "fa1987b756", "D007": "3abb93997e"}
approval: "you have my approval from 6 - 8, JUst work on everything needed before training"
approved_fp: "c31104cdb5"
---

## Decision
Store one joint trace with agent-local loss masks. Verify clean replays and retain recovery views only with ordinary feedback.

## Why
Learn from valid contributions without leaking future events. See METHODOLOGY.md.

## Rules out
Duplicated targets and privileged hints in training.

## Verification log

- 2026-12-20 by Codex: Local views respect read cursors and require verified progress. (against D006@fa1987, D007@3abb93)
- 2026-12-20 approved by Samuel: "use the decisions the other model listed"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:53 UTC: "you added no loop transformer, use the decisions the other model listed, read the project to understand what we intend to do and let start"
- 2026-12-20 approved by Samuel: "you have my approval from 6 - 8, JUst work on everything needed before training"
- 2026-12-20 source: Samuel's thread message 2026-12-20 15:58 UTC. The earlier quote "use the decisions the other model listed" is kept for history.
