# Handoff (2026-12-20)

Read AGENTS.md first. Run `python decisions/check.py` to confirm the graph is sound and to rebuild the live board (`decisions/dashboard.html`).

## Graph state (all checks pass)

| Node | Status | Title |
|---|---|---|
| D001, D003–D005 | accepted | VLM candidates, s3-style RL, reproducible RoboTalk, no assigned leader |
| D002 | rejected | No looped transformers (retired; kept in history) |
| D006–D008 | accepted | Board, progress verification, experience extraction. Quote: "you have my approval from 6 - 8, JUst work on everything needed before training" (Samuel, 15:58 UTC) |
| D009–D012 | accepted | Shared adapter with 80/20 replay, SFT then s3 updates, paired evaluation, 5/1/3 split. Quote: "i approve all except the training yet" (Samuel, 17:47 UTC). Training remains pending |
| T001/W002, T002/W001 | done | Leaderless mode, native replay (Codex) |
| T003/W003 | done | progress.py: handoff credit and milestones, 5/5 tests |
| T004/W004 | done | board.py: public board with optional reads, 7/7 tests |
| T005/W005 | done | extract.py: joint record with per-agent loss masks, 7/7 tests |
| T006/W006 | done | split.py + splits/sdmas_5_1_3.json: frozen split, 4/4 tests |
| T007/W007 | done | sampler.py: mastery and 80/20 sampler, 7/7 tests |
| T008/W008 | done | returns.py: team return, advantage, loss, 6/6 tests |
| T009/W009 | done | evaluate.py: paired scorer, checkpoint guard, 7/7 tests |

## Spending and training rules

- D020 covers one training round after the gate opens (every task has a clean finish). Any other training needs Samuel's explicit go.
- The paid-check cap was $1. Spend reached about $1.25 on 2026-12-20 (pods 3x6bv382wh05j2 and 46e6b5o6swcmcz, both stopped; stopping wipes their disks). Any further spend needs Samuel's go, with the cost stated first.
- Samuel, 2026-12-22: "go ahead, refilled the compute but manage it properly". Set stopAt, copy results off, then stop the pod. This replaces the 2026-12-20 note to keep the pod running. No pod runs now.
- Messages are public (T021): the model never names a recipient; claim.broadcast() addresses every post to the other robot.
- Before each paid or long step, post the plan (what, why, time, cost) to Samuel first.

## Live board

check.py writes `decisions/dashboard.html` on every run. Hooks rebuild it after commit, merge, checkout and rewrite. AGENTS.md makes this a rule. The file is git-ignored.

## Integration status

Branch `research/proposal`. Check git status before assuming local work has been pushed.

- D013-D015 cover the stored benchmarks and serving setup below.
- D016 agreement prompt and tool scoring are implemented (W015). W019 archives both paired runs. Three agreement episodes reached half the goal. Neither arm finished a task.
- W016 verifies 23 symbolic milestones across five training tasks and development coffee. The steak example needs a timing correction in tests. Coffee has resource conflicts.
- W017 reuses the original replay for milestone and handoff checks. The partial fixture uses nine replays including counterfactuals and prefix checks.

- D018 uses claim.py for nonblocking intent messages. W018 records two lemon smoke episodes with native delivery and no mandatory opening. Both attempted action before sending a message.

## Found

The bundled RoboTalk fixture (AddLemonToFish) breaks the release protocol at step 9: the request before the wait never names the release key. extract.py does not count it as a complete success.

## Frozen split

Train: lemon_seasoning_fish, add_sugar_cubes, alcohol_serving_prep, veggie_dip_prep, serve_steak. Development: prepare_coffee. Test: cluster_items_for_clearing, distribute_chicken, serve_meal_juice. Lengths come from the example solutions in the pinned code's task specs, not the dataset.

## Audit fixes, 2026-12-21 (T031, W032)

- star.py needs `--tasks`, an empty output folder, and with `--d019-cue` an even `--episodes-per-task` (each scene runs twice).
- train_sft.py joins replies by each robot's turn order and reports skipped episodes in `sft_plan.json`.
- The sft-star-16 adapter and its prompts are lost with their pod. Copy `sft_turns.jsonl`, `captured_images/` and `adapter/` off a pod before it goes.

## Curriculum, 2026-12-22 (D020, T032, W033)

- `curriculum.py write --stage 1 --out DIR` makes the scenes. `star.py --attempts 8` plays them. `curriculum.py report RUN...` prints finishes and whether training may start.
- Round 1 stopped at the gate: 5 of 112 finished, 1 clean, alcohol 0. No training ran. See `benchmarks/2026-12-22-curriculum-r1/`. The full copy is in `../runs/`, outside git.
- Rerun with the holding line (D022): 8 of 112 finished, 3 clean, alcohol 0. The gate stayed closed. See `benchmarks/2026-12-22-curriculum-r2/`.
- D023 (hint and resume) is built: `resume.py plan RUN --level 2 --out P`, then `star.py --resume-plan P --tasks TASK --max-retries 0`.
- Hinted tries: 7 of 103 finished, 2 clean, alcohol 0 clean. No gain, no training. See `benchmarks/2026-12-22-curriculum-h1/`. D025 to D030 are accepted: memorising check, every turn ends in a call, clear facts, 2B against 4B, wrong-place examples, 22 more tasks.
- D024, D026, D027 and D030 are built (`turn_form.py`, `plan_check.py`, `splits/practice_starts.json`). D025 (`memorising.py`) and D029 (`hindsight.py`) are built, and train_sft.py applies both.
- D028: plain 2B 19 of 112, 4B 47 of 112. Samuel chose the 4B (D031). D024 no longer rejects a plan that lists a finished move. Training waits for the GPU memory test (`train_sft.py --fit-test 4`) and attempts on the wider task set. See `benchmarks/2026-12-22-compare-c1/`.
- `benchmarks/RUN_LOG.md` lists every run for the paper. Add each new run to it.
- train_sft.py now reads pictures at the server size. Old runs store absolute picture paths under /workspace/out.
- D021 (team must beat one robot) is proposed. Stages 2 and later stay closed until Samuel accepts it.
- progress.py now replays with the shared tool list the live run uses.

## Next (local, free)

- Connect the board to the live scheduler and capture per-step local images, messages, tool results and committed changes. Stored benchmark summaries alone cannot reconstruct training examples.
- Turn extract.py records into sampler units with views and verify the target masks.
- Build recovery and prevention views from hint-guided retries (D008).
- Check the multimodal training batch locally before paid training.

## Runpod

Pod `sdmas-robotalk` stops itself. Do not touch it. Samuel trusts the email on its SSH key (16:50 UTC).

## Benchmark, 2026-12-20 (D013, T010, W010, W011)
- Runs live in `benchmarks/`; see `benchmarks/README.md`.
- Oracle replay 12/12. Untrained Qwen3.5-2B baseline 0/36 on 5 train + 1 dev task. Test tasks stay sealed.
- Pod 3x6bv382wh05j2 (A40) is stopped (EXITED). Total spend about $0.52. Stopping wipes its disk: rebuild with serve.py lines plus the RoboTalk setup (about 10 minutes).
- D015 look-once run: still 0/36, but 0 image-cap errors and 5 times more physical actions. The full profile rejected opening exchanges. The leaderless runs isolate later failures in pickup, placement and resource sharing.
- vLLM 0.27.1 cannot start Qwen3.5-2B. D014 pins vLLM 0.35.0: run `python serve.py` for the pod install lines and serve command.
- Pods need `apt-get install libegl1 libgl1` and `MUJOCO_GL=egl`.
- A zero baseline gives RL no signal: training must start with SFT. Training is still not approved.
