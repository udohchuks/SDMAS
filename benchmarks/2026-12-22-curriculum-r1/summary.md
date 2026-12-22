# Curriculum round 1, stage 1: stopped at the gate

112 attempts, each one move from the finish. 5 finished, 1 with no refused call. No training ran.

| Task | Attempts | Finished | Clean |
|---|---|---|---|
| add_sugar_cubes | 32 | 2 | 0 |
| veggie_dip_prep | 48 | 3 | 1 |
| alcohol_serving_prep | 32 | 0 | 0 |

Clean means no refused call. D020 needs a clean finish in every task.

- In the 3D simulator all 14 starts load, and the scripted finishing move works in each (smoke.log).
- In 84 of 112 attempts the robot holding the last object never tried to place it. In 14 it only named another object. (Corrected: the first count, quoted as 80 and 16 in D022, matched text instead of parsed calls.)
- In alcohol, 31 of 32 never tried. The task text says "from the cabinet", and the holder's most common call was navigate_to_fixture.
- The prompt shows the held object with location null. One reply remarked on that. Its effect is not measured.
- The replay used each task's own tool list and lost 4 of the 5 finishes. W033 fixes it. 111 of 112 attempts now replay to the end and give 7 usable segments. The gate count did not depend on it.
