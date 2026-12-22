---
id: W013
title: Look-once wrapper for the prompted model
status: done
date: 2026-12-20
agent: Claude (SDMAS session)
closes: [T012]
files: ["look_once.py", "tests/test_look_once.py"]
depends_on: [W012]
verified: {"W012": "2497abd6f5", "T012": "093753c0c8"}
test_result: "5/5 pass (pytest)"
tested_fp: "63dab2d68d"
---

## Work
`look_once.adapt` copies each RoboTalk request, adds the look-once rule to the system message, cuts pictures to 3 with matching slots, and on a turn with pictures removes get_image and tells the model to act now. `python look_once.py` patches `VllmPolicy.generate` and runs RoboTalk's live evaluation with the same flags.

## How it closes the tasks
T012: all five tests pass.

## Open issues
The live rerun of the 36-episode baseline is stored as its own benchmark run.

## Verification log

- 2026-12-20 by Claude (SDMAS session): Read adapt against D015's three rules and RoboTalk's request format (tool_schemas, image slots). Ran the five tests. (against W012@236f25, T012@d90ada; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): No change to look_once; re-ran its tests. (against W012@07d804, T012@093753; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): No change; upstream README edit only. (against W012@ac54b0, T012@093753; tests 5/5 pass (pytest))
- 2026-12-20 by Claude (SDMAS session): look_once.py finds the user turn anywhere and refuses full mode (T025). Picture and act-now rules unchanged. (against W012@0e1b73, T012@093753; tests 5/5 pass (pytest))
- 2026-12-20 by Antigravity: Re-checked look_once.py after T025: handles last message being user turn and refuses full mode. (against W012@0e1b73, T012@093753; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the serve.py constant and the train_sft.py picture size and import. The serve command is unchanged. (against W012@e5e668, T012@093753; tests 5/5 pass (pytest))
- 2026-12-22 by Claude: Read against the W036 and W037 diff. None of its files changed, only a record it builds on. (against W012@2497ab, T012@093753; tests 5/5 pass (pytest))
