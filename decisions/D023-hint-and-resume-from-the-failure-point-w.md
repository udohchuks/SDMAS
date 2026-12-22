---
id: D023
title: Hint and resume from the failure point, with less detail over time
status: accepted
date: 2026-12-22
depends_on: [D007, D008, D009, D011, D020, D022]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D007": "3abb93997e", "D008": "25a0751b12", "D009": "237d233b7a", "D011": "60073ea7ed", "D020": "a309abb4a6", "D022": "13f9083c9c"}
approval: "yes"
approved_fp: "58b61e58be"
---

## Decision
When a plain attempt fails, the state machine turns it into a hinted second try (STaR). This changes D020's "no hints" for collection only.
1. **Failure point.** The first refused call, or 8 calls with no new milestone. Go back to just after the last credited milestone, or to the start if there is none.
2. **Resume.** Replay the good calls up to that point through RoboTalk's `replay_call_count`, then the model continues. Later calls, refused calls and their messages never enter the history.
3. **Hint.** A template adds facts only. Level 2: which goal conditions are unmet, and why a call was refused. Level 1: unmet conditions only. Level 0: the plain prompt. It never names a next move.
4. **Check.** The joined attempt must replay from its own start with no refusal or conflict. Train on it with the hint removed.
5. **Less detail.** Each task starts at level 2. Drop one level at 12 finishes in the last 20 resumed tries. Go back up below 4.
A clean finish, plain or hinted, opens training for its task. Plain attempts alone count for mastery and the D020 stages. Every evaluation uses the plain prompt.

## Why
84 of 112 robots in round 1 never tried the last move, and 71 with the holding line. In alcohol the text says "dining counter" but the ID is dining_table, so a hint that names the unmet condition in IDs covers that gap. Samuel: "the hint should be a prompt, then resuming from where it failed, so we can make the success trajectory".

## Rules out
Search for the best next move. Hints in training inputs or evaluation. Hiding in the paper that hints were used in training.

## Verification log
- 2026-12-22 by Claude: Checked against D007, D008, D009, D011, D020 and D022. It changes D020's no-hints line for collection only, so it needs Samuel's yes. (against D007@3abb93, D008@25a075, D009@237d23, D011@60073e, D020@a309ab, D022@13f908)
- 2026-12-22 by Claude: Updated the evidence with the rerun and the dining counter naming gap. (against D007@3abb93, D008@25a075, D009@237d23, D011@60073e, D020@a309ab, D022@13f908)
- 2026-12-22 approved by Samuel: "yes"
- 2026-12-22 approved by Samuel: "yes"
