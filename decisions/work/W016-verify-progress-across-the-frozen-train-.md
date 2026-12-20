---
id: W016
title: Verify progress across the frozen train and development split
status: done
date: 2026-12-20
agent: Codex
closes: [T014]
files: ["progress.py", "extract.py", "tests/test_split_progress.py"]
depends_on: [W003, W005]
verified: {"W003": "5b06997b83", "W005": "01448086b4", "T014": "90f7e4ca30"}
test_result: "4/4 pass (pytest)"
tested_fp: "32aaf68659"
---

## Work
progress.milestones tracks pickups, destinations and the coffee power flag. extract.record uses the surviving placement after a reversal.

## How it closes the tasks
T014 covers the five train tasks and development coffee against the pinned spec goals. Test tasks stay sealed.

## Open issues
Symbolic tests only. The original steak example repeats give_space and fails at step 6. The test replaces that duplicate with two communication ticks in memory. Coffee reaches its goal with resource conflicts, so milestone coverage does not certify a clean episode.

## Verification log

- 2026-12-20 by Codex: Checked T014 and W003/W005 against pinned goal conditions and partial, reversed and restored progress. (against W003@a084d5, W005@99a342, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Reviewed upstream records for T015. Rechecked W016 after sharing the original replay across handoff and milestone verification. Prefix and counterfactual replays remain independent. (against W003@820495, W005@a053cd, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Split milestones unchanged; credit now needs a physical call that made the condition true (T023). Synthetic commits in tests name tool and before state. (against W003@5b0699, W005@603a63, T014@90f7e4; tests 4/4 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked progress.py/extract.py after T023/T027; split milestone tests updated for before/tool fields. (against W003@5b0699, W005@014480, T014@90f7e4; tests 4/4 pass (pytest))
