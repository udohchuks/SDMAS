---
id: D018
title: Claim and go: no blocking handshake
status: accepted
date: 2026-12-20
depends_on: [D005, D006, D016]
supersedes: []
scope: []
forbid: []
require: []
approval: "the handshake should not be a blockage, if one agent says it would do the job let it go ahead, so we would do the training"
approved_fp: "3e3d384914"
verified: {"D005": "bdd9bd4601", "D006": "fa1987b756", "D016": "ba5d76b9c3"}
---

## Decision
There is no opening handshake. A robot posts on the board which part it will do, naming exact object and fixture IDs, and may act on that part at once. It never waits for a reply or a confirmation. No call is rejected for message wording or phase labels; only the simulator judges actions. This replaces the "read their reply" step of the D016 rule.

## Why
Samuel: "the handshake should not be a blockage, if one agent says it would do the job let it go ahead, so we would do the training". RoboTalk's scripted handshake caused most of the ~700 rejections in the look-once run.

## Rules out
A leader, a scripted phase order, or any rule that blocks action until a partner replies.

## Verification log

- 2026-12-20 approved by Samuel: "the handshake should not be a blockage, if one agent says it would do the job let it go ahead, so we would do the training"
- 2026-12-20 by Claude (SDMAS session): Fits D005 (no leader) and D006 (public board, posts seen next tick); narrows D016 by removing the wait for a reply. (against D005@bdd9bd, D006@fa1987, D016@ba5d76)
