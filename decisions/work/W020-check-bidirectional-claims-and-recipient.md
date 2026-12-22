---
id: W020
title: Check bidirectional claims and recipient choices
status: done
date: 2026-12-20
agent: Codex
closes: [T019]
files: ["delivery.py", "tests/test_delivery.py", "benchmarks/claim-delivery-cycles.json"]
depends_on: [W005, W018]
verified: {"W005": "ef701e7fe6", "W018": "13e9deb4ae", "T019": "bbdb68b429"}
test_result: "4/4 pass (pytest)"
tested_fp: "30b2be2503"
---

## Work
delivery.py alternates both senders across both sugar cube claims in a controlled diagnostic. The live server was Qwen3.5-2B at temperature zero, seed 42, no images. The prompt requests the unclaimed cube after a scripted message. In all four cases the model attempted to pick up the claimed cube. Switching to an explicit remaining-cube instruction instead yielded four communication calls and no pickups.

## How it closes the tasks
T019 checks both recipient prompts with native AgentRuntime, timing and local supervision masks. For each of 74 archived episodes, the audit verified that every executed communication had delivered_to equal to the intended partner. All 753 matched. The audit file stores the run, scene ID and chronological list of sending cycles. 0 and 1 identify senders. 01 marks both in one decision cycle. Empty lists mean silence.

## Open issues
No acknowledgement is required. Both agents initiated in the paired benchmark but agent_0 opened both lemon smoke episodes. The controlled probe balances first speakers only in the diagnostic. It does not impose a runtime opening order, train weights or demonstrate general understanding. The public board remains separate from native delivery.

## Verification log

- 2026-12-20 by Codex: Read T019, W005 and W018, checked the native request before and after delivery and ran the four cases on Qwen. (against W005@a053cd, W018@1c89fb, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Reviewed W005, W018 and T019. The probe now passes agent_id like live evaluation. Original findings describe the previous prompt. (against W005@a053cd, W018@ff83ae, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Codex: Reviewed T020 and upstream records. Checked the shared goal, both identities, next-turn action and latest claim reminder. (against W005@a053cd, W018@2f35b3, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): Re-checked after W018 re-verification; delivery.py and its diagnostic are unchanged. (against W005@a053cd, W018@e2210a, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): delivery.py unchanged; its requests now see the public schema through claim.adapt. (against W005@a053cd, W018@7588f6, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py gained hide_recipients and safer broadcast (T021); this record's behaviour is unchanged. (against W005@a053cd, W018@b262f3, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): claim.py now wires liveboard and has no reminder (T022, D006 rules out injected text). This record's own behaviour is otherwise unchanged. (against W005@a053cd, W018@52c92e, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): test_delivery now adds the board read before the post is visible, as D006 requires. delivery.py unchanged. (against W005@603a63, W018@23eb52, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked upstream W005/W018; test_delivery updated for explicit board read. (against W005@014480, W018@5ba3f7, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W005@ae4620, W018@96fc22, T019@bbdb68; tests 4/4 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W005@5ea404, W018@96fc22, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W005@106480, W018@96fc22, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W005@106480, W018@529118, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W005@106480, W018@0d9b1e, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: None of its own files changed, only a record it builds on. Read against the W036 and W037 diff. (against W005@106480, W018@13e9de, T019@bbdb68; tests 4/4 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W005@ef701e, W018@13e9de, T019@bbdb68; tests 4/4 pass (pytest))
