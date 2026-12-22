---
id: D027
title: Give each robot its own current facts and the fixture names
status: accepted
date: 2026-12-22
depends_on: [D006, D011, D014, D022]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D006": "fa1987b756", "D011": "60073ea7ed", "D014": "35d428195a", "D022": "13f9083c9c"}
approval: "go ahead with all"
approved_fp: "f0425eacb1"
---

## Decision
Two facts join the plain prompt.
1. **Own state.** The D022 line now says where the acting robot is: "Right now: you hold cup and are at dining_table. agent_1 holds nothing." If it is at no fixture, the line says so. The partner's place is not given.
2. **Names.** One line links each fixture ID to its type when they differ: "Names: dining_table is the dining counter. cab is the cabinet." A template writes it from the initial state in the prompt. The task text stays unchanged.
Both stay on in practice, the untrained baseline, D023 level 0 and every evaluation. They never fade.

## Why
In the 224 plain near-finish attempts, robots "navigated" to objects and left the counter, and tried to pick up what they already held. In alcohol_serving_prep the text says "dining counter" and the ID is dining_table.

## Rules out
Naming a next move, a goal condition or what is unmet. Comparing a trained team with these lines to an untrained team without them.

## Verification log
- 2026-12-22 by Claude: Merged with the drafts Samuel approved together. D026 covers the valid call rule, D025 uses the 10 percent limit. (against D006@fa1987, D011@60073e, D014@35d428, D022@13f908)
- 2026-12-22 approved by Samuel: "go ahead with all"
