---
id: D029
title: Turn a wrong place result into a correct example for the goal it reached
status: accepted
date: 2026-12-22
depends_on: [D007, D008, D009, D020]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D007": "3abb93997e", "D008": "25a0751b12", "D009": "237d233b7a", "D020": "a309abb4a6"}
approval: "go ahead with all"
approved_fp: "f6982afe0f"
---

## Decision
When an attempt misses its goal but a robot really put an object somewhere, keep that move and rewrite the goal to match.
1. The rules engine finds an accepted call that moved an object and met no goal condition.
2. A fixed template writes the new task text from the engine's state: "Put the cup on the decoration."
3. Replay from the attempt's own start: the new goal is false before the move and true after it.
4. The target is the robot's own call. The prompt is what it saw, with only the task text replaced.
5. Drop the example if that robot had already sent or read a message.
6. Hindsight examples are at most half of a round. Pick-ups and opened doors are at most as many as placements.
They never count as finishes, for mastery or for the D020 stages. Every evaluation uses the original goals.

## Why
Wrong placements are real skill that we now throw away. There were 8 in 224 attempts, so the first gain is small.

## Rules out
Goals written by a larger model. Leaving out of the paper that goals were rewritten.

## Verification log
- 2026-12-22 by Claude: Merged with the drafts Samuel approved together. D026 covers the valid call rule, D025 uses the 10 percent limit. (against D007@3abb93, D008@25a075, D009@237d23, D020@a309ab)
- 2026-12-22 approved by Samuel: "go ahead with all"
