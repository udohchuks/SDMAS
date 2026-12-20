---
id: W024
title: Fix training-data extraction
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T023]
files: ["progress.py", "extract.py", "tests/test_extract.py", "tests/test_progress.py", "tests/test_split_progress.py", "tests/test_reuse.py", "tests/test_delivery.py"]
depends_on: [W003, W005, W016, W017, W020, W023]
verified: {"W003": "5b06997b83", "W005": "01448086b4", "W016": "961157342d", "W017": "74082269a0", "W020": "5290bdd787", "W023": "ae07259b8b", "T023": "6a8c1de305"}
test_result: "7/7 pass (pytest)"
tested_fp: "20d88bec9b"
---

## Work
progress._validator turns off RoboTalk's mandatory opening exchange. Milestone credit goes only to a physical call whose commit made the condition true, so a message or an already-true condition earns nothing. handoffs skips the enabler's own failing steps and keeps replaying until a partner step fails. extract._clean_prefix also refuses resource conflicts and protocol errors. A milestone earned by a step that is already a unit target joins that unit. Units carry id, milestones and views for the sampler. local_view shows a teammate post only where the board log says the robot read it; board_reads maps a liveboard log onto trace steps.

## How it closes the tasks
The 7 T023 tests pass. Older tests were updated for the new format: synthetic commits in test_split_progress name their tool and before state, test_delivery adds the read, failed_trace starts from the fixed trace, and test_reuse hashes are re-baselined.

## Open issues
The bundled fixture's release error now yields no units, by design. board_reads assumes one board event per RoboTalk step for each robot and raises when the counts differ.

## Verification log

- 2026-12-20 by Antigravity: Verified T023 changes in progress.py/extract.py alongside T027 board_reads/blocked fixes. (against W003@5b0699, W005@014480, W016@961157, W017@740822, W020@5290bd, W023@ae0725, T023@6a8c1d; tests 7/7 pass (pytest))
