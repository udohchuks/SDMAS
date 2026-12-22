# Methodology

[Indaba 2027 research proposal](README.md) · Pilot protocol

**Status:** Proposed pilot. The modified simulator, milestone rules and training loop have not been validated. See the [research question](README.md).

## 1. Experimental design

Compare the prompted Qwen3.5-4B team (D031) with the same team after self-training. Use one training seed and one shared LoRA adapter. Keep prompts, local observations, tools, scheduling and inference budgets identical. The comparison estimates the combined effect of the training actually completed.

Pin the [RoboTalk code](https://github.com/DorianAtSchool/robotalk) and [dataset](https://huggingface.co/datasets/DorianAtSchool/RoboTalk) revisions. Use the official task split in configs/splits/43_train_10_heldout.json, since the dataset table named train includes held-out records. Before screening, select five training tasks (two easy, two intermediate, one hard) and a separate development task from the 43 training tasks. Select one test task per difficulty phase from the ten held-out tasks. Save task IDs, scene configurations, seeds and ordering. Keep test episodes sealed until checkpoint selection is complete.

## 2. Coordination protocol

Use one inference server and two private agent histories. Both robots receive the same goal, equivalent tools and unique IDs. Verify equivalent skills in the selected scenes. Remove compulsory leader and follower phases from both prompts and validation in a separate simulator mode.

1. Freeze the world and board at the start of each tick. Each agent sees its own images, permitted initial state, action history and unread count. No agent receives the other robot's private observations.
2. A robot may call read_messages() once before acting if it has unread posts. Return unseen teammate posts in order and advance only that reader's cursor. Reading uses inference tokens without advancing the world. Skipped posts remain available.
3. Each runnable robot submits one action. A public post_message(text) uses that slot. Commit accepted posts with sender, sequence ID and tick at the boundary. No private messages or same-tick reads.
4. Check both proposals against the starting state and resource constraints using RoboTalk's concurrent validator. Execute approved skills sequentially. Preserve native wait, deadlock and goal checks. A structured public release key can wake a waiting robot next tick without revealing unread text.
5. Record proposals, accepted calls, actual effects, cursors and delivered text separately. Clear board and histories between episodes. Use the same tick and board semantics throughout. Only training collection permits extra hints or retries.

Before training, test independent actions, conflicting grabs, simultaneous exit and entry at an exclusive fixture, reversed inference order, unread backlogs, repeated reads, releases without reading and episode reset. Treat this as a modified benchmark.

## 3. Verify progress and store experience once

Inspect one task's state and event logs before implementing all five rule sets. Define each milestone's prerequisites, evidence, opportunity window and completion condition. Freeze the rules before collection. The verifier may inspect simulator state unavailable to agents.

| Evidence | Decision |
|---|---|
| A tool call is legal | Necessary for a clean example, insufficient for progress |
| A required item is retrieved | Credit the historical event once per episode |
| The item remains at its destination | Check current state and revoke credit if removed |
| A robot vacates a fixture, posts a signal and its partner reads it and enters | Record a coordinated sequence. Track automatic wake-ups separately. |
| The original goal is reached without rejected or failed calls | Record complete success |

**Silent teamwork counts.** Accept a verified handoff without messages when one robot establishes a condition the other uses. Also accept complementary subtasks that both advance the goal. Label individual skill progress separately. Neither message frequency nor reading earns a bonus.

For SFT, keep an enabling action when the logs show that it established a required condition that remained true until use. If the condition was undone, trace its latest valid restoration. When evidence is missing, leave the attribution unknown. Do not infer causality from timing alone or assume automatic access to the validator's dependencies.

Test wrong objects, wrong senders, reversed order, duplicates and undone placements. A message alone never proves a handoff. Use no external LLM judge.

Order tasks from easier to harder within each balanced batch. Collect one attempt per task at temperature 1.0, up to 16 per task per round within budget. Allow up to three retries per rejected turn during collection only. Log all attempts, including failures.

**One joint record per episode.** Store observations once. Index verified segments by episode, tick range, milestone and per-agent loss mask. Replay from reset through each proposed endpoint with both agents' original context. When removing rejected calls, regenerate context and verify that the cleaned prefix works without retry feedback. Discard targets that depend on removed information. Retain verified segments from failed jobs. Mask the error itself and unrelated actions. A later verified correction can still supply a recovery example. Never infer that a partner's proposed action executed.

For complete successes, retain the full trajectory and use it as the training unit instead of overlapping partial units. For failed episodes, assign overlapping target tokens to only one verified segment. Deduplicate identical scene and action sequences. Keep raw records for audit. Replaying a unit does not copy it into storage.

### Simulator-guided correction

Adapt [STaR](https://arxiv.org/abs/2203.14465) to tool use. Within the existing three-retry limit, first identify the violated precondition. If that fails, give a desired intermediate state from the training verifier without prescribing actions. Track which hint was used. Keep two views of a verified correction in the same record.

- **Prevention.** Remove the failed call and hints, reconstruct both agents' histories and replay from reset. Accept the corrected targets only if they work with ordinary observations and without hints. Replay checks feasibility, not whether the model could already produce the correction unaided.
- **Recovery.** Retain the mistake and ordinary error response as masked context. Supervise only the verified corrective actions. Enable this view only when the deployment interface exposes the same error and permits continuation. Never expose a privileged hint. If the benchmark terminates on error, omit that recovery view.

Sample the underlying unit once per draw, then choose one eligible view so dual-view examples do not receive double priority. Track assisted successes separately. A rejected call still disqualifies the original episode from error-free success. Evaluate recovery only as a diagnostic when continuation is possible.

## 4. Adaptive SFT with uniform replay

Estimate mastery from fresh training attempts, including failures, before filtering. Count at most one eligible opportunity per milestone per episode. If a prerequisite never held, do not count the milestone as failed. Use the original attempt before retry assistance. A successful repair can enter SFT without inflating first-attempt mastery.

For milestone m, let n be eligible episodes and s be verified first-attempt successes in the latest collection round. Use the smoothed estimate p = (s + 1) / (n + 2). When n is zero, retain the previous estimate or initialise at 0.5. Refresh priorities between rounds. Continue checking mastered skills for regression.

| Sampling path | Proposed share | How to draw one training unit |
|---|---:|---|
| Adaptive | 80% | Choose a milestone with probability proportional to 1 − p among milestones with verified examples. Then sample uniformly among units demonstrating it. |
| Uniform replay | 20% | Sample uniformly from all retained units, including older examples and complete successes. |

A full trajectory can be indexed under several milestones but is drawn as one unit. The mixture applies to draws, not tokens. Log actual draws and supervised tokens by milestone and round. Uniform replay gives every retained unit a chance of reuse. It cannot guarantee retention. If no verified examples exist, stop and report the bootstrap failure.

## 5. Training cycle

**SFT first.** Draw one buffer-sized pass with replacement. Reconstruct local histories and train only on selected agent-authored posts, reads and actions. Mask incoming text, images, notifications, unrelated actions and tool results. Use one shared LoRA adapter with proposed rank 16, alpha 32, dropout 0.05 and learning rate 0.0001. Save the checkpoint.

**RL next, if affordable.** Using a simplified synchronous policy gradient inspired by [s³](https://arxiv.org/abs/2611.08615), collect eight fresh attempts on one training scene with the updated policy, independent decoding seeds and no collection-only retries or hints. Never substitute stored demonstrations for on-policy attempts.

Let P(t) be the fraction of verified milestones satisfied at tick t and S be 1 for error-free completion and 0 otherwise. Use equal fixed milestone weights for RL, independent of SFT sampling priorities.

    Progress increment = P(t) − P(t−1)
    Team return = S × (1 − 0.10 × C_tokens − 0.10 × C_actions) + 0.25 × (P(final) − P(initial))

C_tokens is the fraction of the joint generated-token budget used. C_actions is the fraction of the joint action slots used (physical skills, posts and explicit waits divided by twice the tick horizon). Clip each to [0,1]. Reads consume generated tokens but no action slot. The proposed 0.10 weights apply only to successes. Even a maximum-cost success scores at least 0.55, above the maximum failed return of 0.25. Shorter trajectories are only a proxy for efficiency. Track missed handoffs and silence to detect harmful shortcuts.

The return already sums the increments. Standardise returns across attempts using the group mean and standard deviation plus epsilon. Apply the same advantage to both agents' generated decisions in a synchronous policy-gradient update. Skip groups with no reward variation. Record skipped groups, actual updates and costs. Verified experience from these attempts may enter the next SFT round.

**Shared update.** For each attempt g compute one advantage across attempts at the same scene. Use population standard deviation and treat the advantage as constant during backpropagation.

    A_g = (R_g − mean(R)) / (std(R) + epsilon)
    L = −mean_g [A_g × (logp_A,g + logp_B,g)]

Each logp sums the log probabilities of that robot's own sampled tokens under its local history. Exclude incoming text, tool results, notifications and images. Take one optimiser step on the shared adapter per informative group, then resample under the updated policy. There is no learned critic, individual credit model or counterfactual rollout. SFT selects useful steps. RL uses the collective return.

**Stopping.** Continue from the current adapter for at most two cycles. Stop if no new verified examples survive or evaluation funds would be at risk. Compare saved checkpoints on five fixed development scenes, preferring the earlier checkpoint on ties. Identify whether the selected checkpoint includes RL. A single update cannot establish the independent effect of RL.

## 6. Evaluation

Use the same first K fixed scenes per held-out task, up to ten each. Fix K before test access using the cost estimate. If one scene per task per core condition cannot fit, report feasibility only. Use temperature 0.3, matched decoding seeds, no collection-only retries or hints, identical token limits and RoboTalk's horizon of four times the example solution length.

Report complete, error-free jobs within budget as counts and rates per task. Show the paired percentage-point change and scenes solved by only one condition. Include malformed calls, failed preconditions, workspace conflicts, handoffs completed out of required opportunities, posts, reads, unread backlog and tokens per attempt. Separate syntax improvements from evidence of collaboration. Report the number of verified partial and complete examples, replay failures and cost. Results are descriptive for one seed and three tasks.

A teacher reference is optional. Use only training-task demonstrations that replay faithfully after conversion to the public board without assigned roles or leaked messages. Match task coverage and supervised token counts where possible. Train a separate adapter and disclose mismatches. Omit the comparison if conversion or funding fails. No separate ablation runs are planned.

## 7. Runpod budget and execution order

The $10 ceiling covers all spending. Check [Runpod pricing](https://www.runpod.io/pricing) and [storage charges](https://docs.runpod.io/pods/pricing) before deployment. The proposed A40 has 48 GB VRAM. These are stage ceilings, not runtime estimates.

| Stage | Maximum spend | Required output |
|---|---:|---|
| Setup and first paid check | $1.00 | Verified runtime, peak VRAM and cost per attempt, or a documented blocker |
| Baseline and self-generated collection | $3.00 | Usable trajectory count, coverage and replay yield |
| Self-training and development | $2.00 | One adapter and development results |
| Protected final evaluation | $1.50 | Paired prompted and self-trained scores |
| Teacher reference including evaluation | $1.00 | Matched comparison if affordable |
| Optional RL check including evaluation | $0.50 | Reward variance and, only if feasible, an update |
| Storage, transfer, shutdown and fees reserve | $1.00 | Reconcile actual charges |
| **Total** | **$10.00** | |

Prepare scripts locally. Test one native training-task replay separately from self-training, then verify the modified scheduler and rules. Check Qwen image processing, tool parsing and loss masks. Keep visual observations. No compatibility or throughput result is assumed.

Start billing checks at deployment. Disable auto-pay, set a shutdown deadline and allow time to export artifacts. Stop the first paid check before $1 even if setup is incomplete. Measure loading time, peak memory, seconds per attempt, replay yield and one training step where feasible. Recalculate remaining costs before each batch. Protect final evaluation first. Attempt RL before the optional teacher comparison. Export and verify logs and adapters, then terminate the Pod to avoid continuing disk charges.

Record software revisions, split manifests, prompts, verifier versions, seeds, sampling probabilities, adapter lineage, evaluation outcomes and total charges. No paid execution is authorised by this document.
