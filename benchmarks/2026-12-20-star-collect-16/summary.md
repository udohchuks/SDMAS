# star-collect-16

16-episode pure zero-teacher STaR Stage 1 (easy) collection (T029, W030; D019 accepted). Untrained `Qwen/Qwen3.5-2B` on vLLM `0.35.0` (`512x512`, 3-image cap, `max_model_len=16384`), `--vllm-temperature 1.0`, `--max-retries 3`, `--d019-cue`, `--base-seed 20261220`, `max_new_tokens=256`, `unguided` profile via `star.py` with `LiveBoard(defer_posts=True)`.

Pod `dozdkioa71f51m` (NVIDIA A40, `$0.59/h`), `1165.0s` runtime (19m 25s). Account balance moved `$8.9975` -> `$8.8445` over the monitored window. No test or dev tasks accessed (sealed `D012` split).

| Task | Trajectory | Termination | Goal frac | Exec | Rej | Conflicts | Sync (`traj`/`board`) | First sender | Dur | Executed task actions |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| `lemon_seasoning_fish` | `traj_000000` | `budget_exhausted` | 0.00 | 41 | 5 | 4 | 46 / 46 | `agent_0` | 98.2s | {'open_hinged_part': 2, 'give_space': 1} |
| `lemon_seasoning_fish` | `traj_000001` | `budget_exhausted` | 0.00 | 41 | 2 | 1 | 43 / 43 | `agent_1` | 46.0s | {'close_hinged_part': 1, 'pick_up_object': 1} |
| `lemon_seasoning_fish` | `traj_000002` | `mutual_wait_deadlock` | 0.00 | 36 | 2 | 1 | 38 / 38 | `agent_0` | 56.7s | {'wait_for_signal': 2, 'pick_up_object': 1} |
| `lemon_seasoning_fish` | `traj_000003` | `budget_exhausted` | 0.00 | 37 | 3 | 0 | 40 / 40 | `agent_1` | 49.3s | {'give_space': 2, 'pick_up_object': 1} |
| `lemon_seasoning_fish` | `traj_000004` | `mutual_wait_deadlock` | 0.00 | 6 | 2 | 1 | 8 / 8 | `agent_0` | 13.4s | {'wait_for_signal': 2} |
| `lemon_seasoning_fish` | `traj_000005` | `budget_exhausted` | 0.00 | 45 | 3 | 0 | 48 / 48 | `agent_1` | 115.9s | {'wait_for_signal': 1, 'open_hinged_part': 5, 'pick_up_object': 1, 'place_on_object': 1} |
| `lemon_seasoning_fish` | `traj_000006` | `budget_exhausted` | 0.00 | 40 | 5 | 4 | 45 / 45 | `agent_1` | 151.9s | {'pick_up_object': 1} |
| `lemon_seasoning_fish` | `traj_000007` | `mutual_wait_deadlock` | 0.00 | 9 | 2 | 1 | 11 / 11 | `agent_1` | 52.6s | {'wait_for_signal': 2, 'open_hinged_part': 2} |
| `add_sugar_cubes` | `traj_000000` | `budget_exhausted` | 0.00 | 33 | 1 | 0 | 34 / 34 | `agent_0` | 33.3s | {'give_space': 1, 'wait_for_signal': 1} |
| `add_sugar_cubes` | `traj_000001` | `budget_exhausted` | 0.00 | 33 | 1 | 0 | 34 / 34 | `agent_0` | 40.3s | {'give_space': 1} |
| `add_sugar_cubes` | `traj_000002` | `budget_exhausted` | 0.00 | 32 | 1 | 0 | 33 / 33 | `agent_0` | 40.3s | {} |
| `add_sugar_cubes` | `traj_000003` | `budget_exhausted` | 0.50 | 33 | 0 | 0 | 33 / 33 | `agent_1` | 46.3s | {'pick_up_object': 1, 'place_on_object': 1} |
| `add_sugar_cubes` | `traj_000004` | `budget_exhausted` | 0.00 | 33 | 2 | 0 | 35 / 35 | `agent_0` | 41.0s | {'pick_up_object': 2, 'give_space': 3, 'place_on_object': 1, 'wait_for_signal': 1} |
| `add_sugar_cubes` | `traj_000005` | `budget_exhausted` | 0.00 | 33 | 1 | 0 | 34 / 34 | `agent_0` | 84.9s | {'pick_up_object': 1, 'give_space': 1} |
| `add_sugar_cubes` | `traj_000006` | `budget_exhausted` | 0.00 | 33 | 0 | 0 | 33 / 33 | `agent_1` | 211.2s | {'wait_for_signal': 1} |
| `add_sugar_cubes` | `traj_000007` | `budget_exhausted` | 0.00 | 33 | 1 | 0 | 34 / 34 | `agent_1` | 59.1s | {'wait_for_signal': 1} |

## Summary vs `board-smoke` and `star-probe-1`
- **Rejection rate:** `25.7%` (`board-smoke`) -> `12.3%` (`star-probe-1`) -> **`5.65%`** (`31` rejections across 16 episodes; `error_free_trajectory_rate=0.125`).
- **Terminations:** `{'budget_exhausted': 13, 'mutual_wait_deadlock': 3}` (`0` `max_consecutive_rejections`).
- **Both robots acted:** `single_task_action_agent_rate=0.5625` (`7/16` episodes had both agents taking task actions).
- **Board sync:** `act=429`, `post=120` (`549` total vs `549` trajectory steps), `read=76`, `read_messages` leaks=`0`.
- **D019 opening balance:** `first_senders={'agent_0': 8, 'agent_1': 8}` (exact 8/8 split across `agent_0` and `agent_1`).
- **STaR in-turn repairs:** `130/144` (`90.3%`) retried turns repaired in-turn.
- **Curriculum ordering note:** manifest ran `lemon_seasoning_fish` (6 steps) before `add_sugar_cubes` (4 steps); future multi-round manifests must run strictly easiest-first (`add_sugar_cubes` -> `lemon_seasoning_fish` -> `veggie_dip_prep` -> `alcohol_serving_prep` -> `serve_steak`).

## Verified training yield (`train_sft.py --dry-run`)
- `complete_clean`: **0**
- `first_attempt_units`: **3**
- `assisted_units`: **4** (hints: `{'precondition': 1, 'target_state': 3}`)
- `by_kind`: `{'handoff': 1, 'milestone': 6}` (note: the 1 `handoff` is a `navigate_to_fixture(counter) -> give_space(counter)` fixture-clearing handoff in `lemon_seasoning_fish` with `milestones=[]`, not an object handoff).
- `by_view`: `{'prevention': 7, 'recovery': 4}`
- `mastery_p`: `{'lemon_at_cutting_board': 0.1, 'lemon_retrieved': 0.3, 'sugar_cube_1_at_cake_plate': 0.1, 'sugar_cube_1_retrieved': 0.2, 'sugar_cube_2_at_cake_plate': 0.1, 'sugar_cube_2_retrieved': 0.1}`
- `sft_plan`: `7` draws -> `7` supervised examples (80/20 adaptive/uniform via `sampler.Sampler`).

## Key episode note (`add_sugar_cubes/traj_000003`)
- Hit `partial_goal_fraction=0.5` with `0` rejections and `0` conflicts purely via `agent_0` solo (`step 0 get_image -> step 2 pick_up_object(sugar_cube_1) -> step 3 place_on_object(sugar_cube_1, cake_plate)`), followed by 29 steps of navigation + stale messaging loops. Individual skill only, not collaboration.
