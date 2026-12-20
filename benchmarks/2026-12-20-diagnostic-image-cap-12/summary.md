# diagnostic-image-cap-12

Backend vllm, model Qwen/Qwen3.5-2B (untrained, bfloat16), RoboTalk f853248.
Pod 3x6bv382wh05j2 (NVIDIA A40), 2026-12-20T18:26:18Z to 2026-12-20T18:27:52Z, cost $0.02.

| Task | Episodes | Error-free | Final | Goal fraction | Rejected calls | Messages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| add_sugar_cubes | 2 | 0 | 0 | 0.00 | 40 | 0 |
| alcohol_serving_prep | 2 | 0 | 0 | 0.00 | 12 | 0 |
| lemon_seasoning_fish | 2 | 0 | 0 | 0.00 | 19 | 11 |
| prepare_coffee | 2 | 0 | 0 | 0.00 | 55 | 9 |
| serve_steak | 2 | 0 | 0 | 0.00 | 21 | 6 |
| veggie_dip_prep | 2 | 0 | 0 | 0.00 | 47 | 3 |

Overall: 0/12 error-free, 0/12 reached the goal.
