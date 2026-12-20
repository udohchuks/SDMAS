# D013 T010 W010
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from bench import BenchError, score, store


def rec(task, goal, rejected=0, msgs=1, frac=None):
    return {"task_name": task, "fsm_goal_satisfied": goal, "had_rejection": rejected > 0,
            "rejected_total": rejected, "communication_calls": msgs,
            "partial_goal_fraction": frac if frac is not None else (1.0 if goal else 0.0)}


RECORDS = [rec("prepare_coffee", True), rec("prepare_coffee", True, rejected=2),
           rec("prepare_coffee", False, frac=0.5), rec("serve_steak", False, rejected=1, msgs=0, frac=0.25)]
MANIFEST = {"name": "oracle-smoke", "backend": "oracle", "model": None,
            "robotalk_revision": "f853248dfdadd1bb09639c528ad65ecfda26adb9",
            "settings": {"step_budget_factor": 2.0, "temperature": 0.3}, "tasks": ["prepare_coffee", "serve_steak"],
            "pod": {"id": "3x6bv382wh05j2", "gpu": "NVIDIA A40", "usd_per_hour": 0.59},
            "started": "2026-12-20T18:40:00Z", "ended": "2026-12-20T18:50:00Z", "cost_usd": 0.1}


class TestBench(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_scores(self):
        s = score(RECORDS)
        c = s["tasks"]["prepare_coffee"]
        self.assertEqual((c["episodes"], c["error_free"], c["final"]), (3, 1, 2))
        self.assertAlmostEqual(c["goal_fraction"], 2.5 / 3)
        self.assertEqual((c["rejected_calls"], c["messages"]), (2, 3))
        self.assertEqual(s["overall"]["episodes"], 4)
        self.assertAlmostEqual(s["overall"]["error_free_rate"], 0.25)

    def test_refuses_test_tasks(self):
        with self.assertRaises(BenchError):
            score(RECORDS + [rec("serve_meal_juice", True)])
        with self.assertRaises(BenchError):
            store(dict(MANIFEST, tasks=["distribute_chicken"]), RECORDS, "2026-12-20", root=self.root)

    def test_run_folder(self):
        out = store(MANIFEST, RECORDS, "2026-12-20", root=self.root)
        self.assertEqual(out, self.root / "2026-12-20-oracle-smoke")
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         ["manifest.json", "scores.json", "summary.md", "trajectories.jsonl"])
        lines = (out / "trajectories.jsonl").read_text(encoding="utf8").splitlines()
        self.assertEqual([json.loads(l) for l in lines], RECORDS)
        self.assertIn("prepare_coffee", (out / "summary.md").read_text(encoding="utf8"))

    def test_manifest_fields(self):
        with self.assertRaises(BenchError):
            store({k: v for k, v in MANIFEST.items() if k != "cost_usd"}, RECORDS, "2026-12-20", root=self.root)
        out = store(MANIFEST, RECORDS, "2026-12-20", root=self.root)
        saved = json.loads((out / "manifest.json").read_text(encoding="utf8"))
        self.assertEqual(saved, MANIFEST)

    def test_no_overwrite(self):
        store(MANIFEST, RECORDS, "2026-12-20", root=self.root)
        with self.assertRaises(BenchError):
            store(MANIFEST, RECORDS, "2026-12-20", root=self.root)


if __name__ == "__main__":
    unittest.main()
