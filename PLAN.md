# SDMAS implementation plan

**Indaba 2027 · Planning stage · $0 spent of $10**

The first deliverable is one replayable example in which two robots complete a useful handoff, the job later fails, and the training data preserves the contributing actions without rewarding the failure.

[Research question](README.md) · [Experimental protocol and spending limits](METHODOLOGY.md)

## 1. Prove the data path locally

- [ ] Obtain RoboTalk and pin its revision. Inspect the concurrent validator, scheduler, task definitions and event logs. Identify where a proposed action becomes an executed state change. Record any missing state or replay hooks.
- [ ] Save the five training, one development and three test task IDs and seeds. Check split isolation. Select one training task with a verifiable dependency between robots.
- [ ] Replay a native example separately from learning. Verify the goal checker and a rejected action. If source access remains blocked, use a synthetic trace for unit tests only. Leave simulator integration open.
- [ ] Implement one milestone and extract the two local training views. Keep both enabling and completing actions. Mask the later error, incoming messages and observations.

**Pass when** replay confirms the milestone, removing the enabling condition breaks the test, and neither agent sees future or private teammate information. If replay fails, resolve it before expanding to five tasks.

## 2. Build and test the team loop locally

- [ ] Add the leaderless protocol behind a separate mode. Test simultaneous proposals, sequential execution, public posts, unread counts, optional reads and independent cursors.
- [ ] Run scripted cases for a silent handoff, a message-assisted handoff, a conflicting grab, a deadlock and an invalid call followed by a repair. Check that reversing inference order cannot reveal a same-tick post.
- [ ] Implement the other training-task milestones. Check reversals, duplicates and wrong objects. Verify that a repaired success cannot count as an error-free evaluation.
- [ ] Test buffer deduplication, adaptive sampling, uniform replay and loss masks. Test reward bounds and skip RL updates when all returns tie.
- [ ] Prepare a resumable run script, cost ledger, checkpoint export and evaluation report. Test on fixture data without querying the held-out tasks.

**Pass when** a scripted episode produces auditable training examples and a reproducible score. The CPU checks do not establish GPU compatibility.

## 3. Measure feasibility on Runpod

- [ ] Before deployment, confirm authorisation, actual A40 price, funding requirements, storage, disabled auto-pay and shutdown deadline. Include installation time in the first **$1**.
- [ ] Test Qwen3.5-2B image input, valid tool calls, one live team attempt and a masked LoRA step if affordable. Record peak memory, wall time, retained examples and all charges.
- [ ] Forecast remaining spend from measured throughput. Reserve $1.50 for final evaluation and $1 for overhead. Fix the number of scenes per task before opening the test split.

**Stop** if the first $1 is reached, essential measurements are missing or the forecast cannot cover the core comparison. Report the blocker and preserve logs. A failed setup is not a negative research result.

## 4. Train only within measured limits

- [ ] Collect on training scenes only ($3 maximum). Record first-attempt, corrected and clean-replay outcomes separately. If no examples survive, report bootstrap feasibility only. If all examples are individual skills, do not claim demonstrated teamwork.
- [ ] Train one shared LoRA adapter on verified partial and complete experience. Save the SFT checkpoint and development scores ($2 maximum including development).
- [ ] If affordable, run fresh team attempts for a shared-advantage update ($0.50 maximum including any extra evaluation). Log reward variation. Skip if a group cannot fit. A second cycle must fit the original caps.
- [ ] Consider a teacher reference only if converted demonstrations replay faithfully and training plus evaluation fits $1. Otherwise omit it.

**Pass when** the selected checkpoint, actual training stages and evaluation configuration are frozen. No held-out outcomes may influence selection.

## 5. Evaluate and write

- [ ] Run prompted and selected teams on identical held-out scenes within the reserved $1.50. Record per-task successes, paired wins and losses, handoffs, conflicts, invalid calls and token use.
- [ ] Export and verify artifacts before terminating the Pod. Check remaining storage and reconcile spending.
- [ ] Produce one paired results table, one annotated interaction and one failure analysis. State whether any improvement reflects coordination, tool use or both. Report the limits of a one-seed pilot.

**Done when** every reported result is traceable to a run, or a documented feasibility limit explains why the comparison could not be completed.
