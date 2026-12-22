---
id: W012
title: Pin the vLLM serve command
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T011]
files: ["serve.py", "tests/test_serve.py"]
depends_on: [W011]
verified: {"W011": "60eba2d131", "T011": "997cfa09be"}
test_result: "5/5 pass (pytest)"
tested_fp: "64bc8eef7f"
---

## Work
`serve.py` pins vLLM 0.35.0 in its own Python 3.12 environment and builds the serve command with RoboTalk's paper settings (including the 512x512 picture size, missing from the first D013 server), the qwen3_coder and qwen3 parsers, and a guard on the 3-image cap. `python serve.py` prints the pod install lines and the command.

## How it closes the tasks
T011: all five tests pass. The command matches the one that served the D013 benchmark.

## Open issues
Nothing on a pod changes until the next paid run. The stopped pod still has the earlier venv at /workspace/vllm-new.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Compared serve.command() with the D013 server command. Ran the five serve tests. (against W011@868185, T011@87ad1d; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Added --mm-processor-kwargs 512x512 and --mm-processor-cache-gb 2 from configs/experiments.yaml. Ran the serve tests. (against W011@868185, T011@997cfa; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): No change; upstream W011 README edit only. (against W011@1cf301, T011@997cfa; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): serve.py unchanged; upstream change does not touch serving. (against W011@60eba2, T011@997cfa; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W011; serve.py unchanged. (against W011@60eba2, T011@997cfa; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W011@60eba2, T011@997cfa; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against serve.py: the 2B command is unchanged, and a model argument was added. (against W011@60eba2, T011@997cfa; tests 5/5 pass (pytest))
