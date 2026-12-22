# Run log

Every model run so far, failed ones included, for the paper's method and results sections. Add a row and a note for each new run. Settings, seeds and pods are in each folder's `manifest.json` or `summary.md`.

Shared by all runs unless a row says otherwise: Qwen/Qwen3.5-2B, untrained, bfloat16, thinking off, vLLM 0.35.0, 16,384-token context, 3 pictures at 512 by 512, 256 new tokens, RoboTalk f853248, one A40 at $0.59 an hour. The 3 test tasks have never been run.

"Finished" means the team reached the goal. "Clean" means it finished with no refused call.

## Runs

| # | Folder in `benchmarks/` | What changed and why | Attempts | Finished | Clean | Cost |
|---|---|---|---:|---:|---:|---:|
| 1 | 2026-12-20-oracle-replay | Recorded solutions, no model: does the simulator work? | 12 | 12 | 12 | $0.01 |
| 2 | 2026-12-20-smoke-native | First model run, full protocol | 1 | 0 | 0 | $0.01 |
| 3 | 2026-12-20-smoke-leaderless | No coordinator handshake | 1 | 0 | 0 | $0.01 |
| 4 | 2026-12-20-baseline-prompted-qwen35-2b | Baseline, 5 training tasks and 1 development task | 36 | 0 | 0 | $0.04 |
| 5 | 2026-12-20-diagnostic-image-cap-12 | 12 pictures allowed: is the cap of 3 the cause? No | 12 | 0 | 0 | $0.02 |
| 6 | 2026-12-20-baseline-plain-fixed-server | Baseline again after the picture size was fixed on the server | 36 | 0 | 0 | $0.05 |
| 7 | 2026-12-20-look-once-prompted-qwen35-2b | One look before each action (D015) | 36 | 0 | 0 | $0.05 |
| 8 | 2026-12-20-leaderless-look | Look-once without the handshake | 36 | 0 | 0 | $0.06 |
| 9 | 2026-12-20-leaderless-agree | Agreement prompt | 36 | 0 | 0 | $0.06 |
| 10 | 2026-12-20-claim-lemon-smoke | Claim and go prompt | 2 | 0 | 0 | not split out |
| 11 | 2026-12-20-board-smoke | Shared public board (D006) | 4 | 0 | 0 | not recorded |
| 12 | 2026-12-20-star-probe-1 | Retry a refused move with a hint, temperature 1.0 | 4 | 0 | 0 | about $0.06 |
| 13 | 2026-12-20-star-collect-16 | The same on 16 episodes, with the opening cue (D019) | 16 | 0 | 0 | about $0.15 |
| 14 | 2026-12-20-sft-star-16 | First training test: 7 examples, 2 steps. Adapter lost with its pod, never evaluated | - | - | - | about $0.05 |
| 15 | 2026-12-22-curriculum-r1 | Start one move from the goal (D020). 14 starts, 8 attempts each, no retries | 112 | 5 | 1 | $0.28 |
| 16 | 2026-12-22-curriculum-r2 | Prompt line that says what each robot holds (D022). Same seeds | 112 | 8 | 3 | $0.26 |
| 17 | 2026-12-22-curriculum-h1 | Failed attempts of run 16 again, with a hint (D023, level 2) | 103 | 7 | 2 | $0.47 |

Run 17's cost covers the whole pod session, with setup and a training test. The costs of 15 and 16 are estimates from pod time. Small probes without the simulator: `claim-delivery-cycles.json`, `claim-nudge-probe.json`, `public-board-probe.json`.

## Results per task, near-finish starts (finished / clean)

| Task | Run 15 | Run 16 | Run 17, hinted |
|---|---|---|---|
| add_sugar_cubes | 2 / 0 of 32 | 4 / 2 of 32 | 2 / 1 of 28 |
| veggie_dip_prep | 3 / 1 of 48 | 4 / 1 of 48 | 4 / 1 of 43 |
| alcohol_serving_prep | 0 / 0 of 32 | 0 / 0 of 32 | 1 / 0 of 32 |

Run 17 only holds attempts that failed in run 16, so its rate is not a fair pair with run 16.

## What each result led to

- Runs 4 to 9: full tasks give 0 finishes, so there is nothing to learn from. This led to near-finish starts (D020).
- Run 15: in 84 of 112 attempts the robot that held the last object never tried to place it. This led to the holding line (D022).
- Run 16: 71 of 112. The small gain could be chance. In alcohol the text says "dining counter" and the ID is `dining_table`. This led to hints that name unmet conditions in IDs (D023).
- Run 17: hints gave no gain. About 12% of replies in runs 16 and 17 end before they name a move. This led to D026.

## Training

No trained model has been evaluated yet. Training opens only when every practised task has a clean finish. Alcohol has none.
Examples available from runs 15 to 17: 37 draws, 18 distinct prompts, 11 distinct replies. Veggie 26, sugar 11, alcohol 0. D025 sets limits and a check for memorising.

## Corrections

- Run 15's count of robots that never tried to place was first given as 80. The right number is 84. D022 still quotes 80.
- Before 22 December, the replay check used each task's own tool list and lost 4 of 5 real finishes when it built examples. Fixed. The counts above come from the simulator and did not change.
