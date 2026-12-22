# D028 T037
import json
from pathlib import Path
import tempfile
import unittest

import compare_runs
import curriculum


def attempt(finished, legal=True):
    return {"task_name": "t", "trajectory_id": "s1", "fsm_goal_satisfied": finished,
            "steps": [{"legal": legal, "executed": legal}, {"legal": True, "executed": True}]}


class TestCompareRuns(unittest.TestCase):
    def test_counts_finishes_refusals_and_real_plans(self):
        scene = {"messages": [{"role": "user", "content": json.dumps({"cup": {"location": "x"}, "table": {"a": 1}}, indent=1)}]}
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "r-t"
            run.mkdir()
            (run / "live_sim_trajectories.jsonl").write_text(
                "\n".join(json.dumps(a) for a in (attempt(True), attempt(True, legal=False), attempt(False))))
            (run / "sft_turns.jsonl").write_text("\n".join(json.dumps(t) for t in (
                {**scene, "episode": 0, "plan": "Plan: cup -> table"}, {**scene, "episode": 1, "plan": "Plan: I -> table"})))
            row = compare_runs.table(compare_runs.read(tmp, "r"))["all"]
        self.assertEqual((row["attempts"], row["finished"], row["clean"], row["refused"]), (3, 2, 1, 1))
        self.assertEqual((row["plans"], row["real"]), (2, 1))

    def test_a_run_with_a_failed_server_is_refused(self):
        down = attempt(False)
        down["steps"][0]["reason"] = "RuntimeError: vLLM request failed: [Errno 111] Connection refused"
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "r-t"
            run.mkdir()
            (run / "live_sim_trajectories.jsonl").write_text(json.dumps(down))
            (run / "sft_turns.jsonl").write_text("")
            with self.assertRaises(ValueError):
                compare_runs.read(tmp, "r")
            with self.assertRaises(curriculum.CurriculumError):
                curriculum.load_runs([run])

    def test_starts_are_the_unit_of_the_sign_test(self):
        one = {n: [{"finished": False}] * 8 for n in range(6)}
        two = {n: [{"finished": True}] * 8 for n in range(6)}
        self.assertEqual(compare_runs.sign_test(one, two), {"second better": 6, "first better": 0, "same": 0, "p": 0.0312})
        self.assertEqual(compare_runs.sign_test(one, one)["p"], 1.0)


if __name__ == "__main__":
    unittest.main()
