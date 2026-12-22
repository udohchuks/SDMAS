---
id: W019
title: Archive two paired leaderless prompt runs
status: done
date: 2026-12-20
agent: Codex
closes: [T016]
files: ["tests/test_paired_runs.py", "benchmarks/2026-12-20-leaderless-agree/manifest.json", "benchmarks/2026-12-20-leaderless-agree/scores.json", "benchmarks/2026-12-20-leaderless-agree/summary.md", "benchmarks/2026-12-20-leaderless-agree/trajectories.jsonl", "benchmarks/2026-12-20-leaderless-look/manifest.json", "benchmarks/2026-12-20-leaderless-look/scores.json", "benchmarks/2026-12-20-leaderless-look/summary.md", "benchmarks/2026-12-20-leaderless-look/trajectories.jsonl"]
depends_on: [W010, W015]
verified: {"W010": "681d6a641e", "W015": "4a4debc8b1", "T016": "037c469c5b"}
test_result: "3/3 pass (pytest)"
tested_fp: "9525851ec4"
---

## Work
Archived 36 intermediate-profile episodes per arm. Both use look-once. The agreement arm adds D016. No held-out tasks were used.

## How it closes the tasks
T016 checks scene pairing, recomputes scores and reproduces tool counts. Neither arm finished a task. The agreement arm reached half the goal in three episodes. In 22 of its 36 episodes a physical proposal preceded any executed message. The control did so in 31 of 36.

## Open issues
Three passes on 12 scenes do not represent 36 independent scenes. These runs precede the nonblocking D018 change. Tool proposals need separate validation before training.

## Verification log

- 2026-12-20 by Codex: Read T016, W010 and W015. Matched all 36 scene-pass keys and recomputed both tool reports. (against W010@b9088a, W015@66ae47, T016@037c46; tests 3/3 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Paired-run benchmarks unchanged; upstream fixes do not alter stored results. (against W010@681d6a, W015@e93c36, T016@037c46; tests 3/3 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W010/W015; archived paired runs unchanged. (against W010@681d6a, W015@e93c36, T016@037c46; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W010@681d6a, W015@b10bd0, T016@037c46; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: Read against the W036 and W037 diff. None of its files changed, only a record it builds on. (against W010@681d6a, W015@4a4deb, T016@037c46; tests 3/3 pass (pytest))
- 2026-12-22 by Claude: None of its own files changed, only a record it builds on. Read against the W036 and W037 diff. (against W010@681d6a, W015@4a4deb, T016@037c46; tests 3/3 pass (pytest))
