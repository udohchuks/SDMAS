---
id: D017
title: Persist pinned simulator downloads between GPU sessions
status: accepted
date: 2026-12-20
depends_on: [D004, D014]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D004": "478e9f7247", "D014": "35d428195a"}
approval: "work on the persistent, and rebuild cleanly."
approved_fp: "df39aabfa9"
---

## Decision
For a concentrated experiment window, keep the pinned RoboTalk dependencies, expanded kitchen assets, Qwen weights and server environment on a standard Runpod network volume. Preserve paths and base image, verify versions and run a health check before reuse. Keep logs and results in SDMAS independently.

## Why
Samuel prioritised elapsed time on 20 December. The second benchmark pod spent about seven minutes on dependency installation alone. Model serving came up in parallel. The container had no persistent mount. The standard rate listed at https://docs.runpod.io/storage/network-volumes is $0.09/GB/month. A 60 GB allocation would cost $5.40/month, about $0.18/day, even with GPUs stopped. Check capacity, location, available budget and the agreed retention window before provisioning.

## Rules out
No storage purchase, change to a running pod, or retention past a separately authorised spending window without Samuel's approval. Never cache credentials or overwrite an active workspace. Preserve D004 and D014 pins. Do not treat a cache hit as a successful model check.

## Verification log

- 2026-12-20 by Codex: Reviewed D004 and D014. Preserve isolated runtimes, fixed paths and version checks. Storage spending window requires separate approval. (against D004@478e9f, D014@35d428)
- 2026-12-20 approved by Samuel: "work on the persistent, and rebuild cleanly."
