# Handoff (2026-12-20, ~18:30 UTC)

Read AGENTS.md first. Run `python decisions/check.py` to confirm the graph is sound and to rebuild the live board (`decisions/dashboard.html`).

## Graph state (all checks pass)

| Node | Status | Title |
|---|---|---|
| D001, D003–D005 | accepted | VLM candidates, s3-style RL, reproducible RoboTalk, no assigned leader |
| D002 | rejected | No looped transformers (retired; kept in history) |
| D006–D008 | accepted | Board, progress verification, experience extraction. Quote: "you have my approval from 6 - 8, JUst work on everything needed before training" (Samuel, 15:58 UTC) |
| D009–D012 | accepted | Shared adapter with 80/20 replay, SFT then s3 updates, paired evaluation, 5/1/3 split. Quote: "i approve all except the training yet" (Samuel, 17:47 UTC). No training or spending yet |
| T001/W002, T002/W001 | done | Leaderless mode, native replay (Codex) |
| T003/W003 | done | progress.py: handoff credit and milestones, 5/5 tests |
| T004/W004 | done | board.py: public board with optional reads, 7/7 tests |
| T005/W005 | done | extract.py: joint record with per-agent loss masks, 7/7 tests |
| T006/W006 | done | split.py + splits/sdmas_5_1_3.json: frozen split, 4/4 tests |
| T007/W007 | done | sampler.py: mastery and 80/20 sampler, 7/7 tests |
| T008/W008 | done | returns.py: team return, advantage, loss, 6/6 tests |
| T009/W009 | done | evaluate.py: paired scorer, checkpoint guard, 7/7 tests |

## Live board

check.py writes `decisions/dashboard.html` on every run. Hooks rebuild it after commit, merge, checkout and rewrite. AGENTS.md makes this a rule. The file is git-ignored.

## Git

Branch `research/proposal`, pushed to origin (Samuel at 16:50 UTC: "yes commit and push").

## Found

The bundled RoboTalk fixture (AddLemonToFish) breaks the release protocol at step 9: the request before the wait never names the release key. extract.py does not count it as a complete success.

## Frozen split

Train: lemon_seasoning_fish, add_sugar_cubes, alcohol_serving_prep, veggie_dip_prep, serve_steak. Development: prepare_coffee. Test: cluster_items_for_clearing, distribute_chicken, serve_meal_juice. Lengths come from the example solutions in the pinned code's task specs, not the dataset.

## Next (local, free)

- Milestone rules for the five training tasks and the development task (progress.MILESTONES).
- Turn extract.py records into sampler units with views.
- Recovery and prevention views from hint-guided retries (D008).

## Waiting for Samuel's go

The $1 paid check (stage 1 of the training plan). Samuel said "except the training yet": start no paid or training step.

## Runpod

Pod `sdmas-robotalk` stops itself. Do not touch it. Samuel trusts the email on its SSH key (16:50 UTC).
