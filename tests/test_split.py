# D012 T006 W006
import json
import unittest
from split import MANIFEST, SEED, freeze, official, physical_length, thirds


class TestSplit(unittest.TestCase):
    def setUp(self):
        self.m = freeze()

    def test_isolation(self):
        train, dev, test = set(self.m["train"]), set(self.m["development"]), set(self.m["test"])
        self.assertFalse(train & dev or train & test or dev & test)
        off = official()
        self.assertTrue(train | dev <= set(off["train_tasks"]))
        self.assertTrue(test <= set(off["held_out_tasks"]))

    def test_phases(self):
        off = official()
        easy, mid, hard = thirds(off["train_tasks"], self.m["lengths"])
        train = self.m["train"]
        self.assertEqual([len(set(train) & set(p)) for p in (easy, mid, hard)], [2, 2, 1])
        for phase, task in zip(thirds(off["held_out_tasks"], self.m["lengths"]), self.m["test"]):
            self.assertIn(task, phase)
        self.assertEqual(len(self.m["test"]), 3)
        self.assertEqual(len(self.m["development"]), 1)

    def test_length_counts_physical_steps(self):
        steps = [{"tool": t} for t in ("get_image", "communicate", "wait_for_signal",
                                        "open_hinged_part", "pick_up_object")]
        self.assertEqual(physical_length({"steps": steps}), 2)
        self.assertEqual(len(self.m["lengths"]), 53)

    def test_frozen_manifest(self):
        saved = json.loads(MANIFEST.read_text(encoding="utf8"))
        self.assertEqual(saved, self.m)
        self.assertEqual(saved["seed"], SEED)
        self.assertEqual(saved["robotalk_revision"], "f853248dfdadd1bb09639c528ad65ecfda26adb9")


class TestSeed(unittest.TestCase):
    # D012 T026 W027
    def test_seed_recorded(self):
        self.assertEqual(freeze(seed=999)["seed"], 999)
        self.assertEqual(freeze()["seed"], SEED)


if __name__ == "__main__":
    unittest.main()
