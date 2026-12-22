---
id: D026
title: Every turn must end in a tool call
status: accepted
date: 2026-12-22
depends_on: [D011, D014, D024]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D011": "60073ea7ed", "D014": "35d428195a", "D024": "b7646a39e9"}
approval: "go ahead with all"
approved_fp: "cbc2330846"
---

## Decision
The server makes every reply end in a valid tool call. After the D024 plan line, at most 40 tokens, only the form of a tool call can follow. The model alone picks the tool and its arguments. The rules engine still judges the call.
Practice and every evaluation, the untrained model included, use the same setting.

## Why
129 of 1,103 plain replies and 130 of 1,024 hinted replies held no call. Most think aloud and stop at the 256-token limit. In the last plain run that was 129 of 420 refused calls, and one refusal makes an attempt unclean.

## Rules out
Limiting which move, object or place the model may choose. A higher token limit: it costs time and does not promise a call.

## Verification log
- 2026-12-22 by Claude: Checked against its dependencies. Numbers counted from the stored r1, r2 and h1 runs. (against D011@60073e, D014@35d428, D024@961fee)
- 2026-12-22 by Claude: Merged with the drafts Samuel approved together. D026 covers the valid call rule, D025 uses the 10 percent limit. (against D011@60073e, D014@35d428, D024@961fee)
- 2026-12-22 approved by Samuel: "go ahead with all"
- 2026-12-22 by Claude: Read against the D024 edit: a plan may list a move that is already done. Nothing here depends on that rule. (against D011@60073e, D014@35d428, D024@b7646a)
