---
id: D008
title: Extract verified partial and complete experience
status: proposed
date: 2026-12-20
depends_on: [D006, D007]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D006": "fa1987b756", "D007": "3abb93997e"}
---

## Decision
Store one joint trace with agent-local loss masks. Verify clean replays and retain recovery views only with ordinary feedback.

## Why
Learn from valid contributions without leaking future events. See METHODOLOGY.md.

## Rules out
Duplicated targets and privileged hints in training.

## Verification log

- 2026-12-20 by Codex: Local views respect read cursors and require verified progress. (against D006@fa1987, D007@3abb93)
