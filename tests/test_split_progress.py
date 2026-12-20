"""D007 D012 T014. Replay pinned examples locally, without held-out traces."""
import json
from pathlib import Path
import unittest

import native
import progress


class TestSplitProgress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        native.fixture()
        split = json.loads((Path(__file__).parents[1] / "splits/sdmas_5_1_3.json").read_text())
        cls.specs = {}
        for slug in split["train"] + split["development"]:
            path = native.ROOT / "robotalk/tasks/specs/verified" / (slug.replace("_", "") + ".json")
            spec = json.loads(path.read_text(encoding="utf8"))
            cls.specs[spec["composite_task"]] = spec

    def test_coverage(self):
        self.assertEqual(set(progress.MILESTONES) - {"AddLemonToFish"}, set(self.specs))

    def trace(self, task):
        spec = self.specs[task]
        return dict(spec["example_trajectory"], composite_task=task, initial_state=spec["initial_state"])

    def test_replay(self):
        for task, spec in self.specs.items():
            with self.subTest(task=task):
                trace = self.trace(task)
                if task == "ServeSteak":
                    # The example yields the same space twice. Replace the second
                    # yield with two communication ticks while the pan arrives.
                    self.assertEqual(progress.trail(trace)["failed"], 6)
                    steps = list(trace["steps"])
                    steps[6:7] = [dict(steps[1], step=i) for i in (20, 21)]
                    trace["steps"] = steps
                run = progress.trail(trace)
                self.assertIsNotNone(run["goal_at"])
                got = progress.milestones(trace, run)
                names = set()
                for goal in spec["goal_conditions"]:
                    if goal["kind"] == "object_at_location":
                        obj = goal["object_id"]
                        names.update([obj + "_retrieved", obj + "_at_" + goal["location"]])
                    else:
                        names.add("coffee_machine_on")
                self.assertEqual(set(got), names)
                for name, m in got.items():
                    self.assertTrue(m["held_at_end"], name)
                    self.assertEqual(m["credited_at"], [m["held_at"][0]])
                    if name.endswith("_retrieved"):
                        self.assertEqual(trace["steps"][m["first_at"]]["tool"], "pick_up_object")

    def test_partial(self):
        trace = self.trace("PrepareCoffee")
        run = progress.trail(trace)
        pos = next(i for i, c in enumerate(run["commits"]) if c["tool"] == "press_button")
        prefix = run["commits"][:pos]
        got = progress.milestones(trace, dict(commits=prefix, final=prefix[-1]["after"]))
        self.assertTrue(got["mug_at_coffee_machine"]["held_at_end"])
        self.assertFalse(got["coffee_machine_on"]["held_at_end"])
        self.assertEqual(got["coffee_machine_on"]["credited_at"], [])

    def test_revocation(self):
        trace = self.trace("AddSugarCubes")
        run = progress.trail(trace)
        key = "sugar_cube_1_at_cake_plate"
        placed = run["final"]
        removed = dict(placed, objects=dict(placed["objects"], sugar_cube_1={"location": "dining_counter"}))
        run["commits"].append(dict(index=100, tool="pick_up_object", before=placed, after=removed))
        run["final"] = removed
        got = progress.milestones(trace, run)
        self.assertEqual(got[key]["credited_at"], [])
        self.assertTrue(got["sugar_cube_2_at_cake_plate"]["held_at_end"])
        run["commits"].append(dict(index=101, tool="place_on_object", before=removed, after=placed))
        run["final"] = placed
        self.assertEqual(progress.milestones(trace, run)[key]["credited_at"], [101])
