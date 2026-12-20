---
id: T007
title: Mastery estimate and adaptive sampler
status: active
date: 2026-12-20
implements: [D009]
depends_on: []
tests: ["tests/test_sampler.py::TestSampler::test_mastery_smoothing", "tests/test_sampler.py::TestSampler::test_unreachable_not_counted", "tests/test_sampler.py::TestSampler::test_mix_80_20", "tests/test_sampler.py::TestSampler::test_adaptive_prefers_weak", "tests/test_sampler.py::TestSampler::test_unit_drawn_once", "tests/test_sampler.py::TestSampler::test_empty_buffer_stops", "tests/test_sampler.py::TestSampler::test_draw_log"]
assignee: "Claude (SDMAS session)"
verified: {"D009": "237d233b7a"}
---

## Goal
Estimate per-milestone mastery from fresh attempts and draw training units: 80% by milestone weakness, 20% uniform replay. Draws, not tokens, follow the mix.

## Tests
- test_mastery_smoothing: p = (s + 1) / (n + 2) per milestone.
- test_unreachable_not_counted: an episode whose prerequisite never held is not a failure; n = 0 keeps the previous estimate or 0.5.
- test_mix_80_20: over many draws about 80% take the adaptive path and 20% the uniform path.
- test_adaptive_prefers_weak: the adaptive path picks milestones in proportion to 1 - p.
- test_unit_drawn_once: a unit indexed under several milestones, or with two views, gets no extra weight in uniform replay.
- test_empty_buffer_stops: no verified examples raises a bootstrap error.
- test_draw_log: every draw logs its path, milestone, unit and view, and a seed reproduces the draws.

## Done when
The listed tests exist and pass, and a work record closes this task.

## Verification log

- 2026-12-20 claimed by Claude (SDMAS session)
- 2026-12-20 by Claude (SDMAS session): Checked against D009 and METHODOLOGY section 4: smoothing, unreachable milestones, 80/20 draws, one unit per draw. (against D009@237d23)
