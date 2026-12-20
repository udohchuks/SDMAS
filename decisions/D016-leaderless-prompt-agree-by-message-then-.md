---
id: D016
title: Leaderless prompt: agree by message, then test tool calls
status: accepted
date: 2026-12-20
depends_on: [D005, D015]
supersedes: []
scope: []
forbid: []
require: []
approval: "in our set up there is no leader and follower, so it must be in the prompt that they have to communicate to agree, also test pass the handshake can the model do tool call properly"
approved_fp: "10e8966ab7"
verified: {"D005": "bdd9bd4601", "D015": "ff0a1652b6"}
---

## Decision
Run the prompted model in RoboTalk's leaderless mode (no coordinator, no scripted handshake) with the look-once wrapper plus one rule: both robots are equal and must agree by message on who does which part before acting. Measure tool-call quality past the opening: valid replies, accepted physical actions and their rejection causes.

## Why
Samuel: "in our set up there is no leader and follower, so it must be in the prompt that they have to communicate to agree, also test pass the handshake can the model do tool call properly". Fits D005.

## Rules out
Naming a leader or a scripted phase order in the leaderless prompt. Editing the pinned RoboTalk checkout.

## Verification log

- 2026-12-20 approved by Samuel: "in our set up there is no leader and follower, so it must be in the prompt that they have to communicate to agree, also test pass the handshake can the model do tool call properly"
- 2026-12-20 by Claude (SDMAS session): Fits D005 (no coordinator, no mandatory opening) and D015 (look-once kept). (against D005@bdd9bd, D015@ff0a16)
