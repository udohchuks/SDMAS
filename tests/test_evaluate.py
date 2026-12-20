# D011 T009 W009
import unittest
from evaluate import EvaluationError, compare, select_checkpoint

SETTINGS = {"token_budget": 4000, "horizon": 40, "board": "public-optional-read",
            "temperature": 0.3, "seeds": [11, 12]}


def run(results, label="prompted", rl=False, settings=None):
    return {"label": label, "includes_rl": rl, "settings": dict(settings or SETTINGS),
            "results": {k: dict(v) for k, v in results.items()}}


def ok(done=True, errors=0):
    return {"complete": done, "rejected_calls": errors}


BASE = {("serve_meal_juice", 0): ok(False), ("serve_meal_juice", 1): ok(True),
        ("distribute_chicken", 0): ok(False), ("distribute_chicken", 1): ok(False)}
TRAINED = {("serve_meal_juice", 0): ok(True), ("serve_meal_juice", 1): ok(True),
           ("distribute_chicken", 0): ok(True), ("distribute_chicken", 1): ok(False)}


class TestEvaluate(unittest.TestCase):
    def test_requires_identical_scenes(self):
        short = dict(TRAINED)
        short.pop(("distribute_chicken", 1))
        with self.assertRaises(EvaluationError):
            compare(run(BASE), run(short, "trained"))

    def test_requires_identical_settings(self):
        with self.assertRaises(EvaluationError):
            compare(run(BASE), run(TRAINED, "trained", settings=dict(SETTINGS, temperature=1.0)))

    def test_error_free_only(self):
        tool_error = dict(TRAINED)
        tool_error[("serve_meal_juice", 0)] = ok(True, errors=1)
        r = compare(run(BASE), run(tool_error, "trained"))
        self.assertEqual(r["tasks"]["serve_meal_juice"]["trained"]["solved"], 1)

    def test_paired_change(self):
        r = compare(run(BASE), run(TRAINED, "trained"))
        juice = r["tasks"]["serve_meal_juice"]
        self.assertEqual((juice["prompted"]["rate"], juice["trained"]["rate"]), (0.5, 1.0))
        self.assertAlmostEqual(juice["change_pp"], 50.0)
        self.assertAlmostEqual(r["overall"]["change_pp"], 50.0)

    def test_solved_by_one(self):
        r = compare(run(BASE), run(TRAINED, "trained"))
        self.assertEqual(r["only_trained"], [("distribute_chicken", 0), ("serve_meal_juice", 0)])
        self.assertEqual(r["only_prompted"], [])

    def test_sft_only_label(self):
        self.assertEqual(compare(run(BASE), run(TRAINED, "trained"))["trained_label"], "SFT-only")
        self.assertEqual(compare(run(BASE), run(TRAINED, "trained", rl=True))["trained_label"], "SFT + RL")

    def test_selection_refuses_test_scenes(self):
        dev = {"ckpt-1": {("prepare_coffee", 0): 0.4}, "ckpt-2": {("prepare_coffee", 0): 0.4}}
        self.assertEqual(select_checkpoint(dev, test_tasks=["serve_meal_juice"]), "ckpt-1")
        leak = {"ckpt-1": {("serve_meal_juice", 0): 1.0}}
        with self.assertRaises(EvaluationError):
            select_checkpoint(leak, test_tasks=["serve_meal_juice"])


class TestAuditFixes(unittest.TestCase):
    # D011 T026 W027
    def test_selection_needs_matching_scenes(self):
        with self.assertRaises(EvaluationError):
            select_checkpoint({"a": {}}, test_tasks=[])
        with self.assertRaises(EvaluationError):
            select_checkpoint({"a": {("x", 0): 1.0}, "b": {("x", 1): 1.0}}, test_tasks=[])

    def test_from_live(self):
        from evaluate import from_live, solved
        live = [{"task_name": "t", "trajectory_id": "traj_0", "fsm_goal_satisfied": True, "rejected_total": 0},
                {"task_name": "t", "trajectory_id": "traj_1", "fsm_goal_satisfied": True, "rejected_total": 2}]
        got = from_live(live)
        self.assertEqual([solved(got[k]) for k in sorted(got)], [True, False])
        with self.assertRaises(EvaluationError):
            from_live(live + live[:1])


if __name__ == "__main__":
    unittest.main()
