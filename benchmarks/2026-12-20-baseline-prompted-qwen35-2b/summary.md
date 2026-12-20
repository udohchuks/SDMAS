# baseline-prompted-qwen35-2b

Backend vllm, model Qwen/Qwen3.5-2B (untrained, bfloat16), RoboTalk f853248.
Pod 3x6bv382wh05j2 (NVIDIA A40), 2026-12-20T18:20:17Z to 2026-12-20T18:23:58Z, cost $0.04.

| Task | Episodes | Error-free | Final | Goal fraction | Rejected calls | Messages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| add_sugar_cubes | 6 | 0 | 0 | 0.00 | 120 | 0 |
| alcohol_serving_prep | 6 | 0 | 0 | 0.00 | 36 | 0 |
| lemon_seasoning_fish | 6 | 0 | 0 | 0.00 | 74 | 44 |
| prepare_coffee | 6 | 0 | 0 | 0.00 | 58 | 18 |
| serve_steak | 6 | 0 | 0 | 0.00 | 106 | 36 |
| veggie_dip_prep | 6 | 0 | 0 | 0.00 | 141 | 9 |

Overall: 0/36 error-free, 0/36 reached the goal.
