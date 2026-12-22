---
id: D022
title: Tell every robot what each robot holds now
status: accepted
date: 2026-12-22
depends_on: [D006, D011, D018]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D006": "fa1987b756", "D011": "60073ea7ed", "D018": "255a3f7bdd"}
approval: "yes we can utilize prompting to enable them to perform better, then slowly rely less on very detail prompt, ensure you use star approach(what is this again)"
approved_fp: "28926db4a1"
---

## Decision
Every live prompt ends with one line that says what each robot holds at this moment, for example: "Right now: agent_0 holds nothing. agent_1 holds cup." It is part of the plain prompt. Training rollouts, the untrained baseline and every evaluation use it. It gives a fact, never a next move.

## Why
In curriculum round 1, 80 of 112 robots that held the last object never tried to place it. The prompt shows only the state at the start, so a robot must work out its hands from the history. Samuel said yes to adding the line and playing the same 112 attempts again.

## Rules out
Naming an action or a goal in this line. Comparing runs with the line against runs without it as if only training changed.

## Verification log
- 2026-12-22 by Claude: Checked against D006, D011 and D018: a shared fact, same prompt for every condition, blocks nothing. (against D006@fa1987, D011@60073e, D018@255a3f)
- 2026-12-22 approved by Samuel: "yes we can utilize prompting to enable them to perform better, then slowly rely less on very detail prompt, ensure you use star approach(what is this again)"
