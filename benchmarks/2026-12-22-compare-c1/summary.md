# Untrained 2B against 4B (D028)

Same 14 near-finish starts, 8 attempts each, same seeds. Hinted tries repeat each model's own failed plain attempts at level 2. "Finished" is the rules engine's goal. "Clean" means no refused call.

| Task | 2B plain | 4B plain | 2B hinted | 4B hinted |
|---|---|---|---|---|
| add_sugar_cubes | 7 / 1 of 32 | 31 / 19 of 32 | 8 / 0 of 25 | 1 / 1 of 1 |
| veggie_dip_prep | 11 / 2 of 48 | 13 / 8 of 48 | 12 / 5 of 37 | 14 / 7 of 35 |
| alcohol_serving_prep | 1 / 0 of 32 | 3 / 1 of 32 | 0 / 0 of 31 | 4 / 3 of 29 |
| Total (finished / clean) | 19 / 3 of 112 | 47 / 28 of 112 | 20 / 5 of 93 | 19 / 11 of 65 |

- By start, plain: the 4B is better in 8, the 2B in 2, equal in 4 (sign test p = 0.11). For clean finishes 8, 1 and 5 (p = 0.04). Most of the gap is add_sugar_cubes. In veggie the two are close.
- Refused calls, plain: 2B 444 of 1,038, 4B 202 of 825.
- The 2B rose from 8 to 19 of 112 against curriculum-r2 with the same seeds. Clear facts, the plan line and the forced call arrived together, so the gain belongs to all three.
- 3,148 of 3,149 calls named a tool. One 2B hinted reply did not.
- Plans that name only real IDs: 2B 6 of 1,749, 4B 1,061 of 1,400. The 2B writes things like "I -> I".
- Gate: open for the 4B (a clean finish in every task), closed for the 2B (no clean alcohol finish).
- Usable 4B training moves after the plan filter: 18. Most are lost because the plan lists an object that is already in place. Samuel then dropped that rule (D024). There are 80 now. The 2B has 0.
- The simulator's own stricter success check passed 1 (2B plain), 7 (4B plain), 0 (2B hinted) and 2 (4B hinted).
- Most of that gap is not the model's. RoboTalk's own recorded solutions fail the same check in add_sugar_cubes, veggie_dip_prep and serve_steak, and pass in alcohol, lemon and coffee (`2026-12-20-oracle-replay`).
- Over all four runs: veggie passed 0 of 50 finishes, sugar 4 of 47, alcohol 6 of 8. In sugar, all 42 finishes with one placement failed. The 4 that passed had a second cube picked up and placed again.
- The check needs contact with the tray or plate, a position near its middle, and a gripper that is clear of the object. The logs do not say which part fails. Printing each part on a few starts would show it.
- Hinted tries exist only where the plain attempt failed, so they are not a fair pair with the plain ones.

The 4B's server crashed at 11:32:19 UTC with a CUDA memory fault. RoboTalk logged the failed requests as refused calls. All 65 hinted 4B tries were thrown out and played again. No stored run holds a server error. star.py now stops with an error when this happens.

`comparison.txt` holds the counts. The plan counts need `sft_turns.jsonl` from the full copy.

`d030-check/`: the 52 new starts of D030 with their known last move, no model. 52 reached the rules engine's goal, 12 passed the simulator's stricter check.
