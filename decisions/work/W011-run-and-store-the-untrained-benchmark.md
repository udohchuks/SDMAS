---
id: W011
title: Run and store the untrained benchmark
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T010]
files: ["benchmarks/2026-12-20-baseline-prompted-qwen35-2b/manifest.json", "benchmarks/2026-12-20-baseline-prompted-qwen35-2b/scores.json", "benchmarks/2026-12-20-baseline-prompted-qwen35-2b/summary.md", "benchmarks/2026-12-20-baseline-prompted-qwen35-2b/trajectories.jsonl", "benchmarks/2026-12-20-diagnostic-image-cap-12/manifest.json", "benchmarks/2026-12-20-diagnostic-image-cap-12/scores.json", "benchmarks/2026-12-20-diagnostic-image-cap-12/summary.md", "benchmarks/2026-12-20-diagnostic-image-cap-12/trajectories.jsonl", "benchmarks/2026-12-20-oracle-replay/manifest.json", "benchmarks/2026-12-20-oracle-replay/scores.json", "benchmarks/2026-12-20-oracle-replay/summary.md", "benchmarks/2026-12-20-oracle-replay/trajectories.jsonl", "benchmarks/2026-12-20-smoke-leaderless/manifest.json", "benchmarks/2026-12-20-smoke-leaderless/scores.json", "benchmarks/2026-12-20-smoke-leaderless/summary.md", "benchmarks/2026-12-20-smoke-leaderless/trajectories.jsonl", "benchmarks/2026-12-20-smoke-native/manifest.json", "benchmarks/2026-12-20-smoke-native/scores.json", "benchmarks/2026-12-20-smoke-native/summary.md", "benchmarks/2026-12-20-smoke-native/trajectories.jsonl", "benchmarks/README.md"]
depends_on: [W010]
verified: {"W010": "681d6a641e", "T010": "6817bc2aa5"}
test_result: "5/5 pass (pytest)"
tested_fp: "f85a9bb6ad"
---

## Work
Ran D013's three steps on pod 3x6bv382wh05j2 (A40, about 24 minutes, about $0.24) and stored each run with bench.store. Oracle replay 12/12. Smoke native and leaderless run clean and fail. Baseline 0/36 on 5 train + 1 dev task. A diagnostic with a 12-image server cap is still 0/12.

## How it closes the tasks
T010: every run folder has manifest, trajectories, scores and summary, written by bench.store; no test task was run.

## Open issues
vLLM 0.27.1 cannot start Qwen3.5-2B; runs used 0.35.0. Step logs stayed on the pod. A zero baseline gives RL no signal, so training needs SFT first.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read every stored manifest and summary against D013 and T010. Ran the bench tests. (against W010@b9088a, T010@6817bc; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Listed the 21 stored benchmark files. Re-read manifests and summaries against D013 and T010. Ran the bench tests. (against W010@b9088a, T010@6817bc; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): benchmarks/README.md gained the look-once section and a note that the first runs lacked the 512x512 picture size; earlier rows unchanged. (against W010@b9088a, T010@6817bc; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Stored baseline benchmark unchanged; upstream change does not alter it. (against W010@681d6a, T010@6817bc; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W010; archived baseline runs unchanged. (against W010@681d6a, T010@6817bc; tests 5/5 pass (pytest))
