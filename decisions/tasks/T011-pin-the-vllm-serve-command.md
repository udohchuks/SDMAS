---
id: T011
title: Pin the vLLM serve command
status: active
date: 2026-12-20
implements: [D014]
depends_on: [T010]
tests: ["tests/test_serve.py::TestServe::test_pinned_version", "tests/test_serve.py::TestServe::test_paper_settings", "tests/test_serve.py::TestServe::test_parsers", "tests/test_serve.py::TestServe::test_image_cap_guard", "tests/test_serve.py::TestServe::test_install_lines"]
assignee: "Claude (SDMAS session)"
verified: {"T010": "6817bc2aa5", "D014": "35d428195a"}
---

## Goal
Hold the one vLLM version, install steps and serve command for Qwen3.5-2B in `serve.py`, so every pod serves the model the same way.

## Tests
- test_pinned_version: the pinned vLLM version is 0.35.0 and the environment is Python 3.12, apart from RoboTalk's.
- test_paper_settings: the command keeps RoboTalk's paper settings: bfloat16, 16384 tokens, 0.70 GPU memory, prefix caching, 3 images of 512x512 pixels, a 2 GB picture cache, auto tool choice.
- test_parsers: the command uses the qwen3_coder tool parser and the qwen3 reasoning parser.
- test_image_cap_guard: a cap other than 3 is refused unless the run is marked diagnostic.
- test_install_lines: the pod setup lines install vLLM 0.35.0 exactly and the EGL libraries.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Tests cover every rule in D014: version, paper settings, parsers, image cap guard, install. (against T010@6817bc, D014@35d428)
- 2026-12-20 by Claude (SDMAS session): Test description now names the 512x512 picture size and cache that the paper server used. (against T010@6817bc, D014@35d428)
