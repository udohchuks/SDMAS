# Hinted tries (D023): no gain, stopped at the gate

103 failed attempts from curriculum-r2 were tried again with a hint at level 2. No failed attempt had a good prefix, so every try began at its own start scene. No training ran.

| Task | Plain, r2: finished / clean | Hinted: finished / clean |
|---|---|---|
| add_sugar_cubes | 4 / 2 of 32 | 2 / 1 of 28 |
| veggie_dip_prep | 4 / 1 of 48 | 4 / 1 of 43 |
| alcohol_serving_prep | 0 / 0 of 32 | 1 / 0 of 32 |
| Total | 8 / 3 of 112 | 7 / 2 of 103 |

- The two groups are not a fair pair: hinted tries exist only where the plain attempt failed. The rates, 7.1% and 6.8%, show no gain either way.
- Alcohol's first finish came after a refused call, so it is not clean. In alcohol a robot called a place tool in 5 of 32 hinted tries, against 4 of 32 plain attempts.
- 130 of 1,024 hinted replies and 129 of 1,103 plain replies held no tool call. Most think aloud and stop at the 256-token limit. In r2 this is 129 of 420 refused calls.
- Training test, thrown away: 28 examples with pictures, 7 steps, 49 s, peak 33.5 GB. The server loaded the merged model. It exposed one bug, now fixed: maps are stored at 6000 by 4800, and training read them far larger than the server does.
- Examples available from r1, r2 and h1 together: 37 draws, 18 distinct prompts, 11 distinct replies. Veggie 26, sugar 11, alcohol 0.
