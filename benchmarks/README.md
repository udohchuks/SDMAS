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
| baseline-plain-fixed-server | Plain prompt, corrected server (512x512 pictures) | 0/36 |
| look-once-prompted-qwen35-2b | D015 look-once wrapper, same scenes and server | 0/36 |

Findings:
1. The setup works end to end: simulator, assets, data, model server and scoring.
2. RoboTalk's pinned vLLM 0.27.1 cannot start Qwen3.5-2B. vLLM 0.35.0 works.
3. The untrained model loops on `get_image` and breaks the opening protocol. It never makes task progress.
4. A zero baseline gives RL no reward signal. Training must start with supervised fine-tuning.
5. RoboTalk sends vLLM the scene seed (42) as the sampling seed, so repeat passes partly repeat.

## 2026-12-20: look-once prompt (D015)

Pod 3x6bv382wh05j2 again, about 28 more minutes, about $0.28 (total for the day about $0.52).

The first four runs used a server without the paper's 512x512 picture size. The `map` view then overflowed the 16384-token context. `serve.py` now includes it, and both runs below use it.

| Measure (36 episodes each) | Plain prompt | Look-once |
| --- | ---: | ---: |
| Solved | 0 | 0 |
| get_image proposals | 930 | 1034 |
| communicate proposals | 353 | 956 |
| Physical actions proposed (navigate, pick, open, place, close) | 22 | 121 |
| Rejections over the 3-image cap | 419 | 0 |
| Replies with no tool call | 442 | 260 |

Findings:
1. Look-once removes the image-cap failures. The model talks almost 3 times more and proposes over 5 times more physical actions.
2. It still solves nothing. The main blocker is now the opening handshake: about 700 rejections for mixing pictures with handshake messages or sending the wrong coordination phase.
3. 199 replies had no tool call. On a turn without get_image, the model sometimes answers in plain text.
