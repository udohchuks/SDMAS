# SDMAS implementation plan

**Indaba 2027 | Planning | $10 total spending ceiling**

[Research question](README.md) · [Experiment design and budget](METHODOLOGY.md) · [Live decision graph](decisions/GRAPH.md) · [Repository rules](AGENTS.md)

## Start here

The first deliverable is a replayable handoff from a failed two-robot episode. The training examples must preserve both robots' useful actions and exclude the later mistake. Start locally. No GPU spending is authorised by this plan.

**Next decision to propose:** use RoboTalk's native replay and symbolic state to verify one handoff before modifying the communication protocol. First identify what the validator actually exposes. A synthetic trace can test the extraction logic while access is blocked, but cannot establish simulator compatibility.

## Which decisions govern the work?

| Accepted decision | Applies to | Evidence to include in the work record |
|---|---|---|
| [D001](decisions/D001-vlm-only.md) | Candidate selection and inference | The checkpoint accepts an image in the actual agent context. |
| [D002](decisions/D002-no-looped-transformer.md) | Architecture screening | Check the model configuration against the exclusion before running it. |
| [D003](decisions/D003-s3-rl.md) | RL stage | Compare the implemented objective, team reward and update rule with s³. Document any proposed simplification before coding. |

These decisions leave the exact checkpoint, simulator changes, training data selection and evaluation protocol open. The graph is authoritative. The checklist below describes intended work, not approval. Update decision links as choices are accepted.

## Workflow for each implementation task

1. Read the graph and every relevant upstream node. Resolve stale dependencies from the top down. If an accepted decision changes, obtain Samuel's approval again.
2. For each uncovered approach, create one proposed decision from the repository template. Explain it and stop before coding. Record approval with the checker only after Samuel explicitly agrees, quoting his exact words.
3. Tag the implementation with its decision and work IDs. Run the milestone checks below and record actual results, limitations, upstream work and agent name in the work record.
4. Verify the record with the checker. Run both commands below from the repository root. Commit only after both pass, citing the actual decision and work IDs. Keep hooks enabled and let the checker generate the graph.

```powershell
python -m unittest discover -s decisions/tests
python decisions/check.py
```

## Milestones

### 1. Verify one handoff locally

- [ ] Pin RoboTalk and inspect the validator, scheduler, state transitions and replay hooks. Identify how to distinguish proposed, accepted and executed actions.
- [ ] Select one training task. Replay a native example in isolation and test a rejection. Trace an enabling action by one robot to a verified outcome by the other.
- [ ] Extract both local views. Check that no private teammate observations, future events or failed actions become imitation targets.

**Pass when** the valid sequence reaches the milestone and a controlled example missing its prerequisite does not. Record any missing hooks before expanding to other tasks.

### 2. Validate the team loop and training data locally

- [ ] Freeze five training tasks, one development task and three held-out tasks. Check split isolation.
- [ ] Test the leaderless board, optional reads and independent cursors. Reverse proposal order and check that neither robot sees a same-tick post. Preserve sequential physical execution.
- [ ] Test silent and explicit handoffs, conflicting grabs, deadlock, prevention and recovery. Replay cleaned traces without privileged hints.
- [ ] Check deduplication, conditional mastery, adaptive sampling with uniform replay and per-agent loss masks. Exercise the reward bounds and tied-return handling on fixtures.
- [ ] Prepare resumable runs, cost tracking, checkpoint export and scoring without accessing held-out outcomes.

**Pass when** one scripted episode yields reproducible training examples and a score. Keep synthetic and simulator evidence separate.

### 3. Check paid feasibility under D001 and D002

- [ ] Obtain spending authorisation separately. Verify live A40 pricing, storage, funding, disabled auto-pay and a shutdown deadline.
- [ ] Test the proposed Qwen3.5-2B checkpoint with images, tool calls and a live rollout. Time a masked LoRA step if affordable. Record peak memory, throughput and total charges.
- [ ] Fix the paired evaluation size from measured costs. Protect $1.50 for evaluation and $1 for overhead.

**Stop at $1 including setup.** If measurements are missing or the core comparison cannot fit, report the feasibility limit before further spending.

### 4. Train and freeze the checkpoint

- [ ] Collect verified experience on training scenes only ($3 cap). Count complete successes, useful partial segments and verified repairs separately. Stop if none survive.
- [ ] Train the shared adapter on partial and complete experience ($2 including development). Save the SFT checkpoint.
- [ ] Under D003, attempt s³-style RL only if fresh grouped attempts fit $0.50. Record reward variation and completed updates. If infeasible, report SFT-only results. A second cycle must fit existing limits.
- [ ] Include a separate teacher reference only if converted traces replay faithfully and training plus evaluation fits $1.

**Pass when** the selected checkpoint, training stages and evaluation settings are frozen without using test outcomes.

### 5. Evaluate and report

- [ ] Run prompted and trained teams on identical held-out scenes. Report paired outcomes, handoffs, conflicts, tool failures and tokens.
- [ ] Export and verify artifacts before terminating the Pod. Reconcile storage and total charges.
- [ ] Produce a results table, an annotated interaction and a failure analysis. Distinguish better tool use from evidence of collaboration. State the limits of one seed.

**Done when** each result links to a run and verified work record, or the report identifies the measured blocker that prevented completion.
