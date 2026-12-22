---
id: D030
title: Practise on 22 more training tasks and keep 5 for checking
status: accepted
date: 2026-12-22
depends_on: [D004, D012, D020, D025]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D004": "478e9f7247", "D012": "c96b31e4e5", "D020": "a309abb4a6", "D025": "317cc6b701"}
approval: "go ahead with all"
approved_fp: "360d405cd2"
---

## Decision
Widen practice. This changes D012's training list only. prepare_coffee and the three sealed test tasks stay as they are.
1. From the 43 official training tasks, take those where two robots need fewer rounds than one and the solution can end with a placement, without the development task and the three in use: 27 tasks.
2. Five drawn with seed 20261222 are never trained on: bowlandcup, datenight, portionhotdogs, portionyogurt, preparedrinkstation.
3. The other 22 join the three in use, starting one move from the finish. Drop a task only if its start or its checked last move fails in the 3D simulator.
4. Add mirrored starts where the scene allows: agent_1 holds the last object in 20 of the 27.

## Why
Samuel: "ensure we don't overfit too much to a task". Three tasks give few distinct moves. The rule uses only the rules engine, but the idea came after round 1. The paper must say so.

## Rules out
Training on the check-only, development or sealed tasks. Picking or dropping a task by how the model scores on it. Showing the engine's last move to the model.

## Verification log
- 2026-12-22 by Claude: Merged with the drafts Samuel approved together. D026 covers the valid call rule, D025 uses the 10 percent limit. (against D004@478e9f, D012@c96b31, D020@a309ab, D025@317cc6)
- 2026-12-22 approved by Samuel: "go ahead with all"
