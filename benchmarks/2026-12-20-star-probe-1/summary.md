# star-probe-1

First live STaR retry probe (T028, W029). Untrained `Qwen/Qwen3.5-2B` on vLLM `0.35.0` (`512x512`, 3-image cap, `max_model_len=16384`), `--vllm-temperature 1.0`, `--max-retries 3`, `--base-seed 20261220`, `max_new_tokens=256`, `unguided` profile via `star.py` with `LiveBoard(defer_posts=True)` and thread-safe varied request seeds.

Pod `dozdkioa71f51m` (NVIDIA A40, `$0.59/h`), `332.8s` runtime (~`$0.055` compute; account balance moved `$9.30` → `$9.20` including idle/check time). No training run. Sealed test tasks untouched.

| Task | Trajectory | Termination | Goal frac | Exec | Rej | Conflicts | Board sync (`traj`/`board`) | STaR turns (`assisted`/`unres`) | Task-progress physical actions |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `lemon_seasoning_fish` | `traj_000000` | `budget_exhausted` | 0.00 | 41 | 6 | 4 | 47 / 47 | 12 / 1 (`8 pre, 4 tgt`) | 0 (11 `navigate_to_fixture`) |
| `lemon_seasoning_fish` | `traj_000001` | `max_consecutive_rejections` | 0.00 | 28 | 4 | 1 | 32 / 32 | 5 / 0 (`2 pre, 3 tgt`) | 0 (14 `navigate_to_fixture`) |
| `add_sugar_cubes` | `traj_000000` | `budget_exhausted` | 0.00 | 33 | 8 | 0 | 41 / 41 | 9 / 4 (`7 pre, 2 tgt`) | 0 (12 `navigate_to_fixture`) |
| `add_sugar_cubes` | `traj_000001` | `budget_exhausted` | 0.00 | 33 | 1 | 0 | 34 / 34 | 13 / 2 (`8 pre, 5 tgt`) | 1 (`pick_up_object sugar_cube_1`, STaR-repaired) |

## Key numbers vs `board-smoke`
- **Rejection rate:** `25.7%` (38 calls) → **`12.3%`** (19 calls). `max_consecutive_rejections` terminations: `2` → `1`.
- **Both robots took physical actions:** `0/4` (`single_task_action_agent_rate=1.0`) → **`3/4`** (`single_task_action_agent_rate=0.25`).
- **Board / trajectory sync:** exact 1-to-1 on all 4 episodes (`154/154` turns, `0` `read_messages` leaked as rejected acts).
- **STaR repair rate:** `39/46` (`84.8%`) rejected turns repaired in-turn (`25` `precondition`, `14` `target_state`).
- **Verified training yield (`star.summary_stats`):**
  - `complete_clean`: **0**
  - `handoff`: **0**
  - `first_attempt_units`: **0**
  - `assisted_units`: **1** (`sugar_cube_1_retrieved` in `add_sugar_cubes/traj_000001`, hint=`precondition`, views=`['prevention', 'recovery']`)

## Takeaway for cold start
STaR retries dramatically reduce invalid calls and wake up both robots, and the live board/sync/extraction pipeline works end-to-end. However, pure STaR on the untrained 2B model yields **only 1 single-robot pickup milestone and 0 handoffs** in 4 episodes (~5.5 min) — robots still loop on `navigate_to_fixture`, repeat claims after acting, or emit unfulfilled `wait_for_signal` calls.

Wait-for-decision options:
1. Run one more targeted pure-self-training probe (e.g. `D019` opening cue + reverse-curriculum starts) to test if handoffs appear.
2. Pivot deliberately via a new `D###` decision to a tiny converted-demo warm-start using only the 4–5 clean training-task specs (`phases=['None']`, `wait=0`), then run STaR/self-training from there and compare `warm-start-only` vs `warm-start + self-training`.
