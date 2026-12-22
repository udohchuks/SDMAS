---
id: W041
title: Learn from wrong places: rewrite the goal, never above half of a pass
status: done
date: 2026-12-22
agent: Claude
closes: [T040]
files: ["hindsight.py", "train_sft.py"]
depends_on: [W037, W040]
verified: {"W037": "ae73b24905", "W040": "1b3b03d74f", "T040": "cb59ee6e1b"}
test_result: "6/6 pass (pytest)"
tested_fp: "6fbb91da72"
---

## Work
- `hindsight.py` finds accepted placements that met no goal condition in a missed attempt, and replaces only the task text with "Put the cup on the decoration."
- `train_sft.py` mixes them into a pass after the plan filter. They stay outside the units, so they never touch finishes, mastery or stages.

## How it closes the tasks
- T040: six tests. The 4B's 112 plain attempts of D028 give 14 such examples. Four more were dropped because the plan named another place.

## Open issues
- Hinted attempts give none, because only their clean finishes count (D023).
- Pick-ups and opened doors are not used.
- The paper must say that these goals were rewritten.

## Verification log

- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W037@ae73b2, W040@1b3b03, T040@e8363b; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read all 14 rewritten goals next to their plan and call. (against W037@ae73b2, W040@1b3b03, T040@cb59ee; tests 6/6 pass (pytest))
