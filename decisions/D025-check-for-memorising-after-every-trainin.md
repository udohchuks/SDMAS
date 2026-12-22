---
id: D025
title: Check for memorising after every training round
status: accepted
date: 2026-12-22
depends_on: [D009, D011, D012, D020, D023]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D009": "237d233b7a", "D011": "60073ea7ed", "D012": "c96b31e4e5", "D020": "a309abb4a6", "D023": "cadb02d113"}
approval: "go ahead with all"
approved_fp: "5d431f3924"
---

## Decision
Before training, print the spread of the examples. With the wider practice set (D030), no task gives more than 10% of a pass and no identical move appears more than 3 times. Each practised task needs at least 10 distinct prompts.
After training, compare the untrained and trained model, same seeds and plain prompt, on three groups: the practised starts, the practised tasks in a kitchen layout never used in practice, and near-finish starts of seven tasks that are never practised: lemon_seasoning_fish, serve_steak and the five check-only tasks of D030.
If the first group improves and the other two do not, the model is memorising. Stop, and add tasks or scenes before the next round.
These starts are a warning check. The paper's results still come from full tasks (D011), and the 3 test tasks stay sealed.

## Why
Samuel: "ensure we don't overfit too much to a task". The 37 examples we have hold 18 distinct prompts and 11 distinct replies: veggie 26, sugar 11, alcohol 0. Full tasks score 0 today, so they cannot show a change.

## Rules out
Training on the check tasks or the check layout. Reporting the check as a test result.

## Verification log
- 2026-12-22 by Claude: Checked against its dependencies. Numbers counted from the stored r1, r2 and h1 runs. (against D009@237d23, D011@60073e, D012@c96b31, D020@a309ab, D023@cadb02)
- 2026-12-22 by Claude: Merged with the drafts Samuel approved together. D026 covers the valid call rule, D025 uses the 10 percent limit. (against D009@237d23, D011@60073e, D012@c96b31, D020@a309ab, D023@cadb02)
- 2026-12-22 approved by Samuel: "go ahead with all"
