---
id: D020
title: Curriculum with SFT on the team's own trajectories
status: accepted
date: 2026-12-22
depends_on: [D007, D008, D009, D010, D011, D012]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D007": "3abb93997e", "D008": "25a0751b12", "D009": "237d233b7a", "D010": "269e0e5efb", "D011": "60073ea7ed", "D012": "c96b31e4e5"}
approval: "go ahead, refilled the compute but manage it properly"
approved_fp: "22ca5486ea"
---

## Decision
The team plays from moved starts, the simulator's rules check the result, and we run SFT on the verified parts of the team's own play. Repeat with the improved model.
1. Play eight independent attempts per start, one reply per step.
2. Keep a full trajectory only if the team finished with no rejected call. From other attempts keep only verified milestone and handoff segments.
3. Train the shared adapter with the D009 draws.
4. Move the start back in four stages: 1 action left, 2 to 3, 4 or more, full task. Move up at 12 of the last 20 fresh finishes, back below 4 of 20.
Start with add_sugar_cubes, veggie_dip_prep and alcohol_serving_prep.

## Why
No untrained run finished a task. A start near the finish gives real finishes to learn from. Samuel, 22 Dec: "no look ahead", "then we do sft on the rl trajectories".

## Rules out
Look-ahead when choosing or judging moves. Engine-written actions as targets. Hints. Moved starts at evaluation. Rewarding messages.

## Verification log

- 2026-12-22 by Claude: Checked against D007 to D012. Text follows the final draft. The team-finish rule is split into D021 because Samuel had not seen its round definition. (against D007@3abb93, D008@25a075, D009@237d23, D010@269e0e, D011@60073e, D012@c96b31)
- 2026-12-22 approved by Samuel: "go ahead, refilled the compute but manage it properly"
