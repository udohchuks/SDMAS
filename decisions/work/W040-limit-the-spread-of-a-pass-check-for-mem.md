---
id: W040
title: Limit the spread of a pass, check for memorising, and add the memory test
status: done
date: 2026-12-22
agent: Claude
closes: [T039]
files: ["memorising.py", "train_sft.py"]
depends_on: [W037, W038, W039]
verified: {"W037": "ae73b24905", "W038": "02f1b2e2a4", "W039": "503fbafdb5", "T039": "946f6ccb78"}
test_result: "7/7 pass (pytest)"
tested_fp: "fa30350f73"
---

## Work
- `memorising.py` trims a pass to 3 repeats of a move and 10% for each task, lists every broken limit, and compares two models on the three groups of D025.
- `train_sft.py` prints the spread, stores it in `sft_plan.json` and refuses to train when a limit is broken. It refuses runs from another kitchen layout than 11.
- `--fit-test N` runs the N largest examples and keeps no weights. `--checkpointing` uses less memory and more time.

## How it closes the tasks
- T039: seven tests. On the 4B's six runs the pass has 11 examples from 3 tasks, and training is refused.

## Open issues
- Three tasks can never meet the 10% limit. Training needs attempts on the D030 tasks first.
- The layout for the check is not chosen. Its starts need the known last move played in 3D first.
- The memory test has not run. No GPU was used.
- "Improved" means more starts got better than worse. With few starts this can be chance, so read the p value too.

## Verification log

- 2026-12-22 by Claude: Read against the T039 change to train_sft.py: task names on examples, spread limits, layout check, memory test. Extraction and label masking are the same. (against W037@f8843f, W038@7c6b3b, W039@cd9d56, T039@7f6960; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the D024 edit. plan_check.py no longer rejects a finished move. Usable 4B moves go from 18 to 80. (against W037@31b9cd, W038@0dfdd8, W039@fcadf1, T039@946f6c; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the D031 change: the default training model is now the 4B. Nothing else in train_sft.py changed. (against W037@6ce9c8, W038@6cecf6, W039@272d39, T039@946f6c; tests 7/7 pass (pytest))
- 2026-12-22 by Claude: Read against the T040 change to train_sft.py: it adds wrong-place examples after the plan filter and mixes them into the pass. Runs without them load as before. (against W037@ae73b2, W038@02f1b2, W039@503fba, T039@946f6c; tests 7/7 pass (pytest))
