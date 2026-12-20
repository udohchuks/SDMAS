# Benchmarks

Each run has its own folder `<date>-<name>/` with `manifest.json` (settings, pod, cost), `trajectories.jsonl` (RoboTalk episode records), `scores.json` and `summary.md`. `bench.py` writes them (D013, T010, W010) and refuses the three sealed test tasks.

## 2026-12-20: untrained team, before training

Pod 3x6bv382wh05j2 (A40, $0.59 an hour), about 24 minutes, about $0.24.

| Run | What it checks | Result |
| --- | --- | --- |
| oracle-replay | Recorded solutions replay in the live simulator | 12/12 reach the goal |
| smoke-native | Qwen3.5-2B drives the simulator, full protocol | Runs clean, fails the task |
| smoke-leaderless | Same, no coordinator handshake | Runs clean, fails the task |
| baseline-prompted-qwen35-2b | 5 train + 1 dev task, 36 episodes | 0/36, goal fraction 0 |
| diagnostic-image-cap-12 | Is the 3-image server cap the cause? | No: still 0/12 |

Findings:
1. The setup works end to end: simulator, assets, data, model server and scoring.
2. RoboTalk's pinned vLLM 0.27.1 cannot start Qwen3.5-2B. vLLM 0.35.0 works.
3. The untrained model loops on `get_image` and breaks the opening protocol. It never makes task progress.
4. A zero baseline gives RL no reward signal. Training must start with supervised fine-tuning.
5. RoboTalk sends vLLM the scene seed (42) as the sampling seed, so repeat passes partly repeat.
