# Curriculum rerun with the holding line (D022): stopped at the gate

Same 14 starts, 8 attempts each, same seeds as round 1. The only change is the line that says what each robot holds now. No training ran.

| Task | Attempts | Finished, r1 to r2 | Clean, r1 to r2 | Holder never tried to place, r1 to r2 |
|---|---|---|---|---|
| add_sugar_cubes | 32 | 2 to 4 | 0 to 2 | 22 to 20 |
| veggie_dip_prep | 48 | 3 to 4 | 1 to 1 | 31 to 23 |
| alcohol_serving_prep | 32 | 0 to 0 | 0 to 0 | 31 to 28 |

- 5 to 8 finishes in 112 is too small a change to call an effect.
- Alcohol: the task text says "dining counter", but the symbolic ID is dining_table. Some robots post that they will move the cup from the dining table to the counter. Over both runs they made 176 navigate calls to the cabinet or its counter and 29 to dining_table.
- One veggie attempt is left out of the training data because the model sent an empty reply.
