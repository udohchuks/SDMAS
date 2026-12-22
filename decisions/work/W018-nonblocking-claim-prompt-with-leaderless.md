---
id: W018
title: Nonblocking claim prompt with leaderless live entry point
status: done
date: 2026-12-20
agent: Codex
closes: [T018]
files: ["claim.py", "tests/test_claim.py", "benchmarks/2026-12-20-claim-lemon-smoke/manifest.json", "benchmarks/2026-12-20-claim-lemon-smoke/scores.json", "benchmarks/2026-12-20-claim-lemon-smoke/summary.md", "benchmarks/2026-12-20-claim-lemon-smoke/trajectories.jsonl"]
depends_on: [W002, W015]
verified: {"W002": "56719b3bae", "W015": "4a4debc8b1", "T018": "9ad085abfb"}
test_result: "4/4 pass (pytest)"
tested_fp: "aca0a67114"
---

## Work
claim.py combines look-once with a single intent message and immediate action on the next turn. It selects RoboTalk's unguided communication profile and preserves explicit resource releases. Earlier benchmark modes remain available.

## How it closes the tasks
T018 checks prompt isolation, no mandatory phase or reply, and contention with the pinned validator. Run python claim.py with live_sim_eval flags, omitting --communication-mode.

The two lemon smoke episodes emitted 40 parsed tool calls and seven accepted physical actions. Neither finished. Both first attempted physical actions before communicating. One robot picked up the lemon but tried to place it before navigating to the counter.

## Open issues
Live messages still use RoboTalk's two-agent transport. The optional-read public board is a separate integration. Announcing an intent is prompted, not enforced. The unguided profile differs from D016 intermediate mode, so a smoke run cannot isolate a wording effect.

## Verification log

- 2026-12-20 by Codex: Read W002, W015 and T018. Replayed an announcement followed directly by fridge opening and checked conflicting actions. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Added the D018 live smoke evidence and checked its two episodes against the recorded tool calls. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Reviewed W002, W015 and T018. The revised prompt keeps the nonblocking profile and resource checks. Smoke results describe the earlier wording. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Reviewed T020 and upstream records. Checked the shared goal, both identities, next-turn action and latest claim reminder. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py changed under T020 (rule wording, reminder, nudge). W018's smoke benchmark refers to the earlier prompt, as W021 records. Nonblocking behaviour and the unguided profile are unchanged; test_claim passes. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py gained public_schemas and broadcast (T021). The claim-and-go rule and nonblocking flow are unchanged. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py gained hide_recipients and safer broadcast (T021); this record's behaviour is unchanged. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py now wires liveboard and has no reminder (T022, D006 rules out injected text). This record's own behaviour is otherwise unchanged. (against W002@56719b, W015@66ae47, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py broadcast rewritten under T024; the claim-and-go profile is unchanged. (against W002@56719b, W015@e93c36, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked claim.py after T024/T027: broadcast keeps metadata and handles all blocks; main() uses defer_posts=True. (against W002@56719b, W015@e93c36, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W002@56719b, W015@e93c36, T018@9ad085; tests 4/4 pass (unittest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W002@56719b, W015@e93c36, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W002@56719b, W015@b10bd0, T018@9ad085; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the claim.py change: its own functions are unchanged. fact_lines replaces holding_line and adapt adds the plan request. (against W002@56719b, W015@4a4deb, T018@9ad085; tests 4/4 pass (pytest))
