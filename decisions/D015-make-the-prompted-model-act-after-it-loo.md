---
id: D015
title: Make the prompted model act after it looks
status: accepted
date: 2026-12-20
depends_on: [D013, D014]
supersedes: []
scope: []
forbid: []
require: []
approval: "try adapting the prompt or get it to take an action after the image and observation"
approved_fp: "df75dfdbb0"
verified: {"D013": "32b6e0a86c", "D014": "35d428195a"}
---

## Decision
For prompted (untrained) runs, wrap RoboTalk's vLLM policy at run time. Add one prompt rule: look at most once, then act. On a turn that already has pictures, remove get_image from the offered tools, and send at most 3 pictures. Label these runs "prompted + look-once".

## Why
The D013 baseline (0/36) spent 970 of 1617 proposals on get_image and 319 rejections on the 3-image cap. Samuel: "try adapting the prompt or get it to take an action after the image and observation".

## Rules out
Editing the pinned RoboTalk checkout. Comparing look-once runs with trained runs as if they used the plain prompt.

## Verification log

- 2026-12-20 approved by Samuel: "try adapting the prompt or get it to take an action after the image and observation"
- 2026-12-20 by Claude (SDMAS session): Fits D013 (same tasks, sealed test set) and D014 (same server). Pinned RoboTalk untouched. (against D013@32b6e0, D014@35d428)
