---
id: D019
title: Counterbalance opening opportunities in training rollouts
status: proposed
date: 2026-12-20
depends_on: [D005, D008, D018]
supersedes: []
scope: []
forbid: []
require: []
verified: {"D005": "bdd9bd4601", "D008": "25a0751b12", "D018": "255a3f7bdd"}
---

## Decision
During training collection only, alternate the robot invited to announce its intended contribution first across paired attempts on the same scene. Seed which robot starts the pair. Give the invited robot a one-turn prompt, with no assigned subtask or scripted message. Both agents remain free to act or speak immediately. Never require an acknowledgement. Keep ordinary evaluation free of the cue.

Log the invited and actual first sender by decision cycle, including simultaneous and silent openings. Check for verified examples with both senders before claiming role diversity. Exclude the collection cue from training inputs. Keep received text as context and train only the acting robot's verified outputs. Measure whether the partner chose a complementary action on swapped claims.

## Why
Samuel wants either robot to initiate and the recipient to use the information. D018 allows this but does not guarantee variety. W020 tests both directions in a controlled diagnostic. In both original lemon episodes agent_0 opened. Sorting a joint log by agent ID cannot establish initiative.

## Rules out
No permanent leader, forbidden actions, mandatory first message, forced reply, invented training targets, or reward for speaking first. A prompt invitation balances opportunities, not guaranteed outcomes.

## Verification log

- 2026-12-20 by Codex: Compared D005, D008 and D018. Both agents retain action access. The proposed invitation is limited to training collection. (against D005@bdd9bd, D008@25a075, D018@255a3f)
