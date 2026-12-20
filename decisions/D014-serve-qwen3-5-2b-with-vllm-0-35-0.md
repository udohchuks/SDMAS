---
id: D014
title: Serve Qwen3.5-2B with vLLM 0.35.0
status: accepted
date: 2026-12-20
depends_on: [D004, D013]
supersedes: []
scope: []
forbid: []
require: []
approval: "then do the upgrade"
approved_fp: "0d7640ac3f"
verified: {"D004": "478e9f7247", "D013": "32b6e0a86c"}
---

## Decision
Serve the model with vLLM 0.35.0 in its own Python 3.12 environment, beside RoboTalk's pinned checkout. Keep RoboTalk's paper server settings, with the qwen3_coder tool parser and the qwen3 reasoning parser. `serve.py` holds the one pinned command.

## Why
The D013 run showed RoboTalk's vLLM 0.27.1 cannot start Qwen3.5-2B: its image processor fails while profiling. vLLM 0.35.0 served all 50 benchmark episodes.

## Rules out
Editing the pinned RoboTalk checkout. Changing the image cap of 3 outside a labelled diagnostic run.

## Verification log

- 2026-12-20 approved by Samuel: "then do the upgrade"
- 2026-12-20 by Claude (SDMAS session): Fits D004 (pinned RoboTalk untouched, separate env) and D013 (the run that found the 0.27.1 failure). (against D004@478e9f, D013@32b6e0)
