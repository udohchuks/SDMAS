---
id: W024
title: Fix training-data extraction
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T023]
files: ["progress.py", "extract.py", "tests/test_extract.py", "tests/test_progress.py", "tests/test_split_progress.py", "tests/test_reuse.py", "tests/test_delivery.py"]
depends_on: [W003, W005, W016, W017, W020, W023]
verified: {"W003": "25ee412b79", "W005": "ef701e7fe6", "W016": "014b40ef45", "W017": "d4366f38d2", "W020": "82090a2672", "W023": "b8b92e8375", "T023": "6a8c1de305"}
test_result: "7/7 pass (pytest)"
tested_fp: "0b9ef13495"
---

## Work
progress._validator turns off RoboTalk's mandatory opening exchange. Milestone credit goes only to a physical call whose commit made the condition true, so a message or an already-true condition earns nothing. handoffs skips the enabler's own failing steps and keeps replaying until a partner step fails. extract._clean_prefix also refuses resource conflicts and protocol errors. A milestone earned by a step that is already a unit target joins that unit. Units carry id, milestones and views for the sampler. local_view shows a teammate post only where the board log says the robot read it; board_reads maps a liveboard log onto trace steps.

## How it closes the tasks
The 7 T023 tests pass. Older tests were updated for the new format: synthetic commits in test_split_progress name their tool and before state, test_delivery adds the read, failed_trace starts from the fixed trace, and test_reuse hashes are re-baselined.

## Open issues
The bundled fixture's release error now yields no units, by design. board_reads assumes one board event per RoboTalk step for each robot and raises when the counts differ.

## Verification log

- 2026-12-20 by Antigravity: Verified T023 changes in progress.py/extract.py alongside T027 board_reads/blocked fixes. (against W003@5b0699, W005@014480, W016@961157, W017@740822, W020@5290bd, W023@ae0725, T023@6a8c1d; tests 7/7 pass (pytest))
- 2026-12-21 by Claude: T031 re-check: read this record against the W032 diff (extract blocked-wait rule, claim/liveboard read hint, star/train_sft joins, guards, pairing). Its goal still holds and its tests pass. (against W003@5b0699, W005@ae4620, W016@29aa17, W017@228f26, W020@43cb18, W023@7d982a, T023@6a8c1d; tests 7/7 pass (unittest))
- 2026-12-22 by Claude: Read against the W033 edits. Only milestones already true at a moved start lose credit, a refused call blocks a full example, and moved starts are refused in evaluation. Normal starts behave as before. (against W003@575564, W005@5ea404, W016@475381, W017@f94742, W020@3faa5c, W023@dbc166, T023@6a8c1d; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the replay fix. The replay now uses the live run's shared tool list, so it accepts calls that ran. The rest is unchanged. (against W003@3f0115, W005@106480, W016@6f6e03, W017@a34916, W020@6658d9, W023@f92878, T023@6a8c1d; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the D022 holding line in claim.py and star.py. It adds one text item to the user message; the rest is unchanged. (against W003@3f0115, W005@106480, W016@6f6e03, W017@a34916, W020@be6316, W023@f435b1, T023@6a8c1d; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W003@3f0115, W005@106480, W016@6f6e03, W017@a34916, W020@0ebd5d, W023@ad1805, T023@6a8c1d; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: None of its own files changed, only a record it builds on. Read against the W036 and W037 diff. (against W003@3f0115, W005@106480, W016@6f6e03, W017@a34916, W020@19dcf0, W023@409dfd, T023@6a8c1d; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the T037 and T038 change: goal milestones for new tasks, serial setup moves, check tasks refused in training, and a stop when the model server fails. Old tasks and starts give the same results. (against W003@25ee41, W005@ef701e, W016@014b40, W017@d4366f, W020@82090a, W023@b8b92e, T023@6a8c1d; tests 7/7 pass (pytest))
