# look-once-prompted-qwen35-2b

Backend vllm, model Qwen/Qwen3.5-2B (untrained, bfloat16), RoboTalk f853248.
Pod 3x6bv382wh05j2 (NVIDIA A40), 2026-12-20T19:27:06Z to 2026-12-20T19:37:31Z, cost $0.05.

| Task | Episodes | Error-free | Final | Goal fraction | Rejected calls | Messages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| add_sugar_cubes | 6 | 0 | 0 | 0.00 | 139 | 29 |
| alcohol_serving_prep | 6 | 0 | 0 | 0.00 | 122 | 45 |
| lemon_seasoning_fish | 6 | 0 | 0 | 0.00 | 168 | 48 |
| prepare_coffee | 6 | 0 | 0 | 0.00 | 220 | 84 |
| serve_steak | 6 | 0 | 0 | 0.00 | 187 | 33 |
| veggie_dip_prep | 6 | 0 | 0 | 0.00 | 190 | 76 |

Overall: 0/36 error-free, 0/36 reached the goal.
