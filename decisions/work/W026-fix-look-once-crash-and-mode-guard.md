---
id: W026
title: Fix look-once crash and mode guard
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T025]
files: ["look_once.py", "agree.py", "tests/test_look_once.py"]
depends_on: [W013, W015]
verified: {"W013": "177516ecba", "W015": "4a4debc8b1", "T025": "dcde3de61f"}
test_result: "2/2 pass (pytest)"
tested_fp: "b61c38b336"
---

## Work
look_once.adapt finds the last user message anywhere in the list and returns the prompt unchanged when there is none. look_once.arguments refuses full mode in both spellings and adds intermediate when no mode is given; look_once.py and agree.py use it.

## How it closes the tasks
The 2 T025 tests pass and fail on the previous look_once.py.

## Open issues
intermediate keeps RoboTalk's longer communicate text that mentions a recipient; claim.py's unguided public profile is the current live path.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read look_once.py and agree.py against T025; the 2 new tests fail on the previous look_once.py and pass now. (against W013@9e50e0, W015@e93c36, T025@dcde3d; tests 2/2 pass (pytest))
- 2026-12-20 by Antigravity: Verified T025 changes in look_once.py, agree.py, and tests/test_look_once.py. (against W013@9e50e0, W015@e93c36, T025@dcde3d; tests 2/2 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W013@460c68, W015@b10bd0, T025@dcde3d; tests 2/2 pass (pytest))
- 2026-12-22 by Claude: Read against the W036 and W037 diff. None of its files changed, only a record it builds on. (against W013@177516, W015@4a4deb, T025@dcde3d; tests 2/2 pass (pytest))
- 2026-12-22 by Claude: None of its own files changed, only a record it builds on. Read against the W036 and W037 diff. (against W013@177516, W015@4a4deb, T025@dcde3d; tests 2/2 pass (pytest))
