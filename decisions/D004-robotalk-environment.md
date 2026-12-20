---
id: D004
title: Establish a reproducible RoboTalk environment before modifying coordination
status: accepted
date: 2026-12-20
depends_on: []
supersedes: []
scope: []
forbid: []
require: []
approval: "go ahead. create a new pod"
approved_fp: "0e3ec57422"
---

## Decision
Use a pinned RoboTalk checkout and isolated Python 3.11 environment on Linux. Prepare locally where possible, then check an authorised Runpod workspace for GPU, driver, storage and rendering compatibility. Replay one native training example and a rejected action before changing the simulator.

## Why
Samuel prioritised environment setup. A working native baseline separates installation issues from later changes to agent communication.

## Rules out
No custom coordination rules or training in this step. No paid deployment without separate authorisation. The first paid check including setup must stay within $1 of the $10 total.

## Verification log

- 2026-12-20 approved by Samuel: "go ahead. create a new pod"
