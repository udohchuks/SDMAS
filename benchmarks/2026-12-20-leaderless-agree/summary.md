# leaderless-agree

Backend vllm, model Qwen/Qwen3.5-2B (untrained, bfloat16), RoboTalk f853248.
Pod 46e6b5o6swcmcz (NVIDIA A40), 2026-12-20T20:13:23Z to 2026-12-20T20:25:52Z, cost $0.06.

| Task | Episodes | Error-free | Final | Goal fraction | Rejected calls | Messages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| add_sugar_cubes | 6 | 0 | 0 | 0.17 | 84 | 58 |
| alcohol_serving_prep | 6 | 0 | 0 | 0.00 | 35 | 28 |
| lemon_seasoning_fish | 6 | 0 | 0 | 0.00 | 40 | 49 |
| prepare_coffee | 6 | 0 | 0 | 0.00 | 33 | 40 |
| serve_steak | 6 | 0 | 0 | 0.08 | 67 | 54 |
| veggie_dip_prep | 6 | 0 | 0 | 0.00 | 60 | 34 |

Overall: 0/36 error-free, 0/36 reached the goal.
