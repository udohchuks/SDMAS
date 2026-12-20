---
id: D012
title: Freeze a 5/1/3 task split ranked by solution length
status: proposed
date: 2026-12-20
depends_on: [D004]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D004": "478e9f7247"}
---

## Decision
RoboTalk has no difficulty labels. Rank tasks by the step count of their example solution in the pinned dataset and cut each list into thirds. With a fixed seed, draw 2 easy, 2 intermediate and 1 hard training task plus 1 development task from the 43 official training tasks, and 1 test task per third from the 10 held-out tasks. Save the manifest with both revisions and test that no task crosses sets.

## Why
METHODOLOGY section 1 asks for difficulty phases. Solution length is the only measure available before any model runs.

## Rules out
Choosing tasks after seeing model results. Any held-out record in training.

## Verification log
- 2026-12-20 by Claude (SDMAS session): Uses the pinned RoboTalk revision and its official split, as D004 requires. No training or paid step. (against D004@478e9f)
