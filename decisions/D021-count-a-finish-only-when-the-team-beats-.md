---
id: D021
title: Count a finish only when the team beats one robot
status: proposed
date: 2026-12-22
depends_on: [D020]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D020": "a309abb4a6"}
---

## Decision
From stage 2, a finish counts for D020 only if the team used fewer physical rounds than the better single robot needs from the same start (`max_physical_rounds`). A physical round is a simulator time at which a robot tried a physical action. Pictures, messages, board reads and waits do not count. Where neither robot can finish alone, any clean finish counts. Starts where a second robot saves no rounds are skipped. A slower finish is treated as a failed attempt.

## Why
One robot can finish almost every task alone, so any finish gives little reason to respect a partner's claim. Limits come from an offline search and never score a move.

## Rules out
Counting talk as a round. Grading messages.

## Verification log

- 2026-12-22 by Claude: Split from the final draft. Waits for Samuel's yes. The first run does not use it. (against D020@a309ab)
