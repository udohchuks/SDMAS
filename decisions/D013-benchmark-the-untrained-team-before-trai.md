---
id: D013
title: Benchmark the untrained team before training
status: accepted
date: 2026-12-20
depends_on: [D004, D005, D006, D011, D012]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D004": "478e9f7247", "D005": "bdd9bd4601", "D006": "fa1987b756", "D011": "60073ea7ed", "D012": "c96b31e4e5"}
approval: "for now runt he model , I still need a closer look at  the training"
approved_fp: "8d864796ca"
---

## Decision
On the A40 pod, inside the $1 paid-check cap, run three steps in order. First, replay the six chosen tasks' recorded solutions through RoboTalk's live simulator (no model). Second, run one Qwen3.5-2B episode in native mode and one in leaderless mode. Third, run the prompted team on the 5 training and 1 development tasks with D011's settings. Store every run under `benchmarks/<date>-<name>/` with a manifest, raw trajectories, scores and a summary.

## Why
Samuel asked to prove the setup runs and to measure the team's current level before training, stored in this project.

## Rules out
Running the 3 test tasks before checkpoint selection. Spending past $1 without a new go.

## Verification log
- 2026-12-20 by Claude (SDMAS session): Fits D004 (pinned env, paid check under $1), D005/D006 (leaderless mode and board), D011 settings, D012 split with test tasks sealed. (against D004@478e9f, D005@bdd9bd, D006@fa1987, D011@60073e, D012@c96b31)
- 2026-12-20 approved by Samuel: "for now runt he model , I still need a closer look at  the training"
- 2026-12-20 source: Samuel 18:03 UTC, replying to the request "approve 13, spend $1". Read as a go for D013 and the $1 paid check. Training is not approved.
