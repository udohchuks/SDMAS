---
id: W012
title: Pin the vLLM serve command
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T011]
files: ["serve.py", "tests/test_serve.py"]
depends_on: [W011]
verified: {"W011": "868185df40", "T011": "87ad1de896"}
test_result: "5/5 pass (pytest)"
tested_fp: "49006dafbb"
---

## Work
`serve.py` pins vLLM 0.35.0 in its own Python 3.12 environment and builds the serve command with RoboTalk's paper settings, the qwen3_coder and qwen3 parsers, and a guard on the 3-image cap. `python serve.py` prints the pod install lines and the command.

## How it closes the tasks
T011: all five tests pass. The command matches the one that served the D013 benchmark.

## Open issues
Nothing on a pod changes until the next paid run. The stopped pod still has the earlier venv at /workspace/vllm-new.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Compared serve.command() with the D013 server command. Ran the five serve tests. (against W011@868185, T011@87ad1d; tests 5/5 pass (pytest))
