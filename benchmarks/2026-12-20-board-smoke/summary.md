# board-smoke

First live run with board.py wired in (T022, W023). Untrained Qwen3.5-2B on vLLM 0.35.0, temperature 0.3, seed 20261220, max 256 new tokens, unguided profile, claim.py entry.
Pod dozdkioa71f51m (A40, $0.59/h), 2026-12-20 21:26 to 21:30 UTC. claim.py f4cb6069ffaa, liveboard.py e147870c5827 (before read_messages was limited to cycles with unread posts).

| Task | Trajectory | Termination | Goal fraction | Messages | Rejected |
| --- | --- | --- | ---: | ---: | ---: |
| lemon_seasoning_fish | traj_000000 | budget_exhausted | 0.00 | 28 | 2 |
| lemon_seasoning_fish | traj_000001 | budget_exhausted | 0.00 | 34 | 2 |
| add_sugar_cubes | traj_000000 | max_consecutive_rejections | 0.00 | 6 | 19 |
| add_sugar_cubes | traj_000001 | max_consecutive_rejections | 0.00 | 4 | 15 |

Board: every post committed and was read only from a later cycle. Robots called read_messages 34 times across the 4 episodes. Some reads came when nothing was unread; the offer is now limited to cycles with unread posts.
Behaviour: in the lemon task both robots claimed the same job ("I will retrieve the lemon from the fridge") and repeated it. Sugar-cube rejections were holding errors (picking a second object, placing an object not held).
Raw trajectories stay on the pod at /workspace/robotalk/outputs/board-smoke.
