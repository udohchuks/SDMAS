# D025 D030 T038
import json
from pathlib import Path
import tempfile
import unittest

import curriculum
import native
import progress
import train_sft

native.fixture()
STARTS = curriculum.load_starts(curriculum.PRACTICE)
CHECK = {"bowl_and_cup", "date_night", "portion_hot_dogs", "portion_yogurt", "prepare_drink_station"}


class TestPractice(unittest.TestCase):
    def test_every_start_is_one_checked_move_from_the_goal(self):
        for s in STARTS:
            with self.subTest(f"{s['task']}/{s['id']}"):
                scene = curriculum.scene(s)
                self.assertEqual(scene["steps"], [])
                self.assertNotIn("checked_last_move", json.dumps(scene))
                trace = {"composite_task": scene["composite_task"], "initial_state": scene["initial_state"],
                         "steps": [{"step": 0, "reasoning": "x", **s["checked_last_move"]}]}
                run = progress.trail(trace)
                self.assertEqual(run["goal_at"] is not None, True)
                got = progress.milestones(trace, run)
                self.assertTrue(all(m["held_at_end"] for m in got.values() if m["kind"] == "persistent"))
                self.assertTrue(any(m["credited_at"] for m in got.values()))

    def test_each_task_has_a_mirrored_start(self):
        self.assertEqual(len(STARTS), 52)
        for task in {s["task"] for s in STARTS}:
            plain, mirrored = (next(s for s in STARTS if s["task"] == task and s["mirrored"] == m) for m in (False, True))
            one, two = (curriculum.start_state(s)["agents"] for s in (plain, mirrored))
            self.assertEqual((one["agent_0"], one["agent_1"]), (two["agent_1"], two["agent_0"]))

    def test_check_tasks_are_never_practised_or_trained(self):
        everything = curriculum.load_starts() + STARTS
        practised = {s["task"] for s in curriculum.usable(everything, 1)}
        self.assertEqual(len(practised), 24)
        self.assertFalse(practised & curriculum.CHECK_TASKS)
        self.assertEqual({s["task"] for s in curriculum.usable(everything, 1, check=True)}, CHECK)
        for task in curriculum.CHECK_TASKS:
            with self.subTest(task), self.assertRaises(ValueError):
                train_sft.check_tasks([task])

    def test_practice_tasks_are_official_training_tasks(self):
        split = json.loads((native.ROOT / "configs/splits/43_train_10_heldout.json").read_text(encoding="utf8"))
        ours = json.loads(train_sft.SPLIT.read_text(encoding="utf8"))
        train = json.dumps(split).split("heldout")[0]
        for task in {s["task"] for s in STARTS}:
            self.assertIn(f'"{task}"', json.dumps(split))
            self.assertNotIn(task, ours["test"] + ours["development"])

    def test_wide_set_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            ids = curriculum.write(tmp, 1, curriculum.load_starts() + STARTS)
            self.assertEqual((len(ids), sum(map(len, ids.values()))), (24, 14 + 42))
            self.assertEqual(len(list(Path(tmp).glob("*/*/original_trajectory.json"))), 56)


if __name__ == "__main__":
    unittest.main()
