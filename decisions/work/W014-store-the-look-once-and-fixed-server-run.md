---
id: W014
title: Store the look-once and fixed-server runs
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T012]
files: ["benchmarks/2026-12-20-baseline-plain-fixed-server/manifest.json", "benchmarks/2026-12-20-baseline-plain-fixed-server/scores.json", "benchmarks/2026-12-20-baseline-plain-fixed-server/summary.md", "benchmarks/2026-12-20-baseline-plain-fixed-server/trajectories.jsonl", "benchmarks/2026-12-20-look-once-prompted-qwen35-2b/manifest.json", "benchmarks/2026-12-20-look-once-prompted-qwen35-2b/scores.json", "benchmarks/2026-12-20-look-once-prompted-qwen35-2b/summary.md", "benchmarks/2026-12-20-look-once-prompted-qwen35-2b/trajectories.jsonl", "benchmarks/README.md"]
depends_on: [W013]
verified: {"W013": "177516ecba", "T012": "093753c0c8"}
test_result: "5/5 pass (pytest)"
tested_fp: "01b5b56e74"
---

## Work
Ran the plain prompt and look_once.py side by side on the same 36 scenes with serve.py's corrected server, and stored both with bench.store. Both solve 0/36. Look-once removes all 419 image-cap rejections and raises physical action proposals from 22 to 121.

## How it closes the tasks
T012: the wrapper runs live through RoboTalk without errors; its effect is measured against a paired plain run.

## Open issues
The opening handshake now causes most rejections. The first four D013 runs lacked the 512x512 picture size; their README note says so.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read both manifests and summaries; checked the README table against the analysis output. Ran the look-once tests. (against W013@ba974b, T012@093753; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Stored benchmark unchanged; look_once fix does not alter recorded runs. (against W013@9e50e0, T012@093753; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W013; archived look-once runs unchanged. (against W013@9e50e0, T012@093753; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W013@460c68, T012@093753; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the W036 and W037 diff. None of its files changed, only a record it builds on. (against W013@177516, T012@093753; tests 5/5 pass (pytest))
