# Can Small Language Models Teach Themselves to Collaborate? Self-Training for Multi-Robot Coordination

**Indaba 2027 · Proposed pilot · $10 spending limit**

Can two robot agents improve their teamwork by learning from their own verified actions, even when they rarely finish a job?

Imagine one robot clearing the fridge, announcing that it is free and letting its partner retrieve the milk. The partner then drops the milk. The job failed, but the team demonstrated a useful handoff. Our study asks whether training on experiences like this can improve performance on unseen tasks.

## Approach

See the [implementation plan](PLAN.md) for milestones, tests and budget checkpoints.

Two robots with equivalent skills share one Qwen3.5-4B model and a common task. Each sees its own observations and chooses when to read a public message board. They decide how to divide the work without an assigned leader. Decisions are simultaneous. Physical skills execute sequentially.

We plan to adapt [RoboTalk](https://github.com/DorianAtSchool/robotalk) to record joint episodes and verify progress with task-specific rules. A single buffer holds verified partial segments and complete successes. Silent coordination counts when both robots make verified contributions. The main training process uses no external teacher or LLM judge.

During collection, the simulator can flag a violated constraint and let the team try again. We train prevention from clean replays and recovery only from feedback available during normal operation. Both views share one episode record.

Supervised fine-tuning (SFT) prioritises successful examples of skills the team still struggles with. The proposed mix is 80% adaptive sampling and 20% uniform replay across partial and complete experiences. When affordable, reinforcement learning (RL) follows SFT using fresh attempts and a shared reward for progress and completion. Both agents receive the same advantage for a team attempt. Among otherwise equivalent successes, fewer generated tokens and actions earn a higher return.

## What counts as success?

Compare the prompted and trained teams on the same three held-out tasks. Report whether the selected checkpoint includes RL. A teacher-trained reference is optional and requires compatible demonstrations and spare funds. The primary outcome is completing a job without tool errors. Inspect handoffs and workspace conflicts separately to see whether gains extend beyond generating valid calls.

The first paid check is capped at $1. If the team cannot produce replayable demonstrations, report that limitation. Untrained baseline runs have started; see [benchmarks](benchmarks) and [HANDOFF.md](HANDOFF.md) for results and spend (about $1.25 by 20 Dec 2026, plus a running A40 pod at $0.59/h). No training has been run. The [methodology](METHODOLOGY.md) defines the protocol, sampling rule, spending limits and evaluation.
