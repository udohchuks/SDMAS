# Handoff (2026-12-20, ~17:40 UTC)

Read AGENTS.md first. Run `python decisions/check.py` to confirm the graph is sound and to rebuild the live board (`decisions/dashboard.html`).

## Graph state (all checks pass)

| Node | Status | Title |
|---|---|---|
| D001, D003–D005 | accepted | VLM candidates, s3-style RL, reproducible RoboTalk, no assigned leader |
| D002 | rejected | No looped transformers (retired; kept in history) |
| D006–D008 | accepted | Board, progress verification, experience extraction. Quote: "you have my approval from 6 - 8, JUst work on everything needed before training" (Samuel, 15:58 UTC) |
| D009–D011 | proposed | Shared adapter with 80/20 replay, SFT then s3 updates, paired evaluation. Wait for Samuel's yes |
| D012 | proposed | Freeze a 5/1/3 task split ranked by solution length. Waits for Samuel's yes |
| T001/W002, T002/W001 | done | Leaderless mode, native replay (Codex) |
| T003/W003 | done | progress.py: handoff credit and milestones, 5/5 tests |
| T004/W004 | done | board.py: public board with optional reads, 7/7 tests |
| T005/W005 | done | extract.py: joint record with per-agent loss masks, 7/7 tests |

## Live board

check.py writes `decisions/dashboard.html` on every run. Hooks rebuild it after commit, merge, checkout and rewrite. AGENTS.md makes this a rule. The file is git-ignored.

## Git

Branch `research/proposal`, several commits ahead of origin. NOT pushed: ask Samuel first.

## Found

The bundled RoboTalk fixture (AddLemonToFish) breaks the release protocol at step 9: the request before the wait never names the release key. extract.py does not count it as a complete success.

## Blocked on Samuel

- D012 before the split manifest and its isolation test.
- D009 before mastery estimates and the 80/20 sampler.
- D010 before the team return, advantage and RL fixtures.
- D011 before the paired evaluation scorer.

## Not done yet (needs no new decision)

- Wire board.py into the live agent loop (needs the model, so the paid pod).
- Recovery and prevention views from hint-guided retries (D008).
- Milestone rules for the other selected tasks (after D012).

## Runpod

Pod `sdmas-robotalk` stops itself. Do not touch it. Its SSH key carries an email that is not Samuel's: Samuel should check it.
