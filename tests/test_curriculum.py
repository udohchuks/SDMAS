# D007 D008 D011 D012 D020 T032
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import curriculum
import evaluate
import extract
import progress
import star
import train_sft
from tests.test_sft_fixes import step, turn


def stage_1(task):
    return next(s for s in curriculum.load_starts() if s["task"] == task and s["stage"] == 1)


def trace_of(start, calls):
    """A symbolic run from one moved start. calls = [(agent, tool, args)]."""
    s = curriculum.scene(start)
    return {"composite_task": s["composite_task"], "initial_state": s["initial_state"],
            "steps": [{"step": n, "agent": a, "tool": t, "args": k, "reasoning": "x"}
                      for n, (a, t, k) in enumerate(calls)]}


# add_sugar_cubes: cube 1 is on the plate and agent_1 holds cube 2.
START = stage_1("add_sugar_cubes")
FINISH = ("agent_1", "place_on_object", {"object_id": "sugar_cube_2", "support_object_id": "cake_plate"})


class TestCurriculum(unittest.TestCase):
    def test_every_start_replays_cleanly(self):
        starts = curriculum.load_starts()
        self.assertEqual(len(starts), 98)
        self.assertEqual(len({(s["task"], s["id"]) for s in starts}), 98)
        for s in starts:
            with self.subTest(f"{s['task']}/{s['id']}"):
                self.assertIn("agents", curriculum.start_state(s))
        broken = dict(START, setup_calls=START["setup_calls"][:1] * 2)
        with self.assertRaises(curriculum.CurriculumError):
            curriculum.start_state(broken)

    def test_only_open_training_starts_are_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            ids = curriculum.write(tmp, 1)
            self.assertEqual({t: len(i) for t, i in ids.items()},
                             {"add_sugar_cubes": 4, "veggie_dip_prep": 6, "alcohol_serving_prep": 4})
            manifest = json.loads((Path(tmp) / "manifest.json").read_text())
            self.assertEqual(manifest["trajectory_ids_by_task"], ids)
        for stage in (2, 3, 4):
            with self.subTest(stage), self.assertRaises(curriculum.CurriculumError):
                curriculum.usable(curriculum.load_starts(), stage)
        self.assertEqual(curriculum.usable([dict(START, use="skip")], 1), [])
        for held_out in ("serve_meal_juice", "prepare_coffee"):
            with self.subTest(held_out), self.assertRaises(ValueError):
                curriculum.usable([dict(START, task=held_out)], 1)

    def test_start_file_matches_the_replayed_state(self):
        s = curriculum.scene(START)
        self.assertEqual(s["steps"], [])
        self.assertNotIn("setup_calls", json.dumps(s))
        state = s["initial_state"]
        self.assertEqual(state["agents"]["agent_1"]["held_object"], "sugar_cube_2")
        self.assertEqual(state["objects"]["sugar_cube_1"]["location"], "cake_plate")
        self.assertNotIn("held_by", json.dumps(state))
        from robotalk.evaluation.live_sim_eval import FsmMirror, _budget_reference_action_count
        mirror = FsmMirror(composite_task=s["composite_task"], trajectory=s, communication_mode="unguided")
        self.assertFalse(mirror.goal_satisfied)
        self.assertEqual(_budget_reference_action_count(s) * 2 * 2, 8)
        call = {"agent": FINISH[0], "tool": FINISH[1], "args": dict(FINISH[2])}
        self.assertEqual(mirror.validate_cycle_preconditions([call]), {})
        mirror.commit({"step": 0, "reasoning": "x", **call})
        self.assertTrue(mirror.goal_satisfied)

    def test_replay_accepts_the_live_tool_list(self):
        # Live play gives every task the shared tools. VeggieDipPrep's own list has no place_on_object.
        start = next(s for s in curriculum.load_starts() if s["task"] == "veggie_dip_prep" and s["id"] == "start_040")
        won = trace_of(start, [("agent_0", "navigate_to_fixture", {"fixture_id": "counter"}),
                               ("agent_0", "place_on_object", {"object_id": "cucumber", "support_object_id": "tray"})])
        t = progress.trail(won)
        self.assertEqual((t["failed"], t["goal_at"] is not None), (None, True))
        self.assertEqual([u["kind"] for u in extract.record(won)["units"]], ["complete"])
        self.assertIsNone(progress.trail(trace_of(start, [
            ("agent_1", "navigate_to_fixture", {"fixture_id": "tray"})]))["failed"])

    def test_each_start_runs_n_times(self):
        rows = {"add_sugar_cubes": [{"trajectory_id": "start_000"}, {"trajectory_id": "start_001"}]}
        got = star.repeated_episodes(lambda *a, **k: rows, 3)()["add_sugar_cubes"]
        self.assertEqual([r["trajectory_id"] for r in got], ["start_000"] * 3 + ["start_001"] * 3)
        opts, rest = star._strip_cli(["--attempts", "8", "--max-retries", "0", "--tasks", "add_sugar_cubes"])
        self.assertEqual((opts["attempts"], opts["max_retries"], rest), (8, 0, ["--tasks", "add_sugar_cubes"]))
        for bad in (["--attempts", "0"], ["--attempts=2", "--d019-cue"]):
            with self.subTest(bad), self.assertRaises(ValueError):
                star._strip_cli(bad)

    def test_done_milestones_earn_no_credit_or_failure(self):
        done = {"sugar_cube_1_retrieved", "sugar_cube_1_at_cake_plate", "sugar_cube_2_retrieved"}
        idle = trace_of(START, [("agent_0", "get_image", {"views": ["top_view"]})])
        self.assertEqual(progress.done_at_start(idle), done)
        self.assertEqual(star.reached_milestones(idle, progress.trail(idle)), {"sugar_cube_2_at_cake_plate"})
        # Taking a placed cube off and putting it back is not progress.
        before = progress.trail(trace_of(START, [FINISH]))["commits"][0]["before"]
        lifted = deepcopy(before)
        lifted["agents"]["agent_0"]["held_object"] = "sugar_cube_1"
        lifted["objects"]["sugar_cube_1"]["location"] = "held_by_agent_0"
        redo = {"commits": [{"index": 0, "tool": "pick_up_object", "before": before, "after": lifted},
                            {"index": 1, "tool": "place_on_object", "before": lifted, "after": before}],
                "final": before}
        self.assertEqual([m["credited_at"] for m in progress.milestones(idle, redo).values()], [[]] * 4)
        won = progress.milestones(trace_of(START, [FINISH]))
        self.assertEqual({n for n, m in won.items() if m["credited_at"]}, {"sugar_cube_2_at_cake_plate"})

    def test_rejected_call_blocks_the_full_trajectory(self):
        trace = trace_of(START, [("agent_1", "get_image", {"views": ["top_view"]}), FINISH])
        self.assertEqual([u["kind"] for u in extract.record(trace)["units"]], ["complete"])
        rec = extract.record(trace, rejected=True)
        self.assertFalse(rec["outcome"]["complete"])
        self.assertEqual([(u["kind"], u["targets"]) for u in rec["units"]], [("milestone", {"agent_1": [1]})])

    def test_duplicate_keeps_the_clean_run(self):
        trace = trace_of(START, [("agent_1", "get_image", {"views": ["top_view"]}), FINISH])
        refused, clean = extract.record(trace, rejected=True), extract.record(trace)
        for order in ([refused, clean], [clean, refused]):
            ds = train_sft.build_dataset(order, [{0: "a"}, {0: "b"}])
            self.assertEqual([u["kind"] for u in ds["units"]], ["complete"])
            self.assertEqual(ds["turns_by_episode"][clean["episode"]], {0: "ab"[order.index(clean)]})

    def _run(self, root, name, start, ok_first=True):
        """One star.py folder with one attempt: an optional refused call, then the finish."""
        run = root / name
        run.mkdir()
        agent, tool, args = FINISH
        calls = [] if ok_first else [("agent_1", "pick_up_object", {}, False)]
        calls.append((agent, tool, args, True))
        key = {"task_name": start["task"], "trajectory_id": start["id"]}
        turns = [turn(a, t, k, board_episode=0) for a, t, k, _ in calls]
        (run / "live_sim_trajectories.jsonl").write_text(json.dumps(
            {**key, "steps": [step(a, t, k, ok) for a, t, k, ok in calls]}))
        (run / "star_log.json").write_text(json.dumps([turns]))
        (run / "board_log.json").write_text(json.dumps([[{"agent": a, "event": "act"} for a, *_ in calls]]))
        (run / "sft_turns.jsonl").write_text("\n".join(json.dumps(
            {**t, "episode": 0, "task": start["task"], "trajectory_id": start["id"],
             "messages": [], "image_paths": [], "tool_schemas": []}) for t in turns))
        return run

    def test_collections_merge(self):
        other = next(s for s in curriculum.load_starts() if s["task"] == START["task"] and s["stage"] == 1
                     and s["id"] != START["id"]
                     and curriculum.start_state(s)["agents"]["agent_1"]["held_object"] == "sugar_cube_1")
        finish = dict(FINISH[2], object_id="sugar_cube_1")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curriculum.write(root / "data", 1)
            a = self._run(root, "a", START)
            b = self._run(root, "b", other, ok_first=False)
            text = (b / "live_sim_trajectories.jsonl").read_text().replace("sugar_cube_2", "sugar_cube_1")
            (b / "live_sim_trajectories.jsonl").write_text(text)
            self.assertIn(json.dumps(finish), text)
            ds, p, stats = train_sft.load_collection([a, b], root / "data")
            one, _, _ = train_sft.load_collection(a, root / "data")
        self.assertEqual(stats["skipped"], [])
        self.assertEqual([u["kind"] for u in ds["units"]], ["complete", "milestone"])
        self.assertEqual(len(one["units"]), 1)
        self.assertEqual(p["sugar_cube_1_retrieved"], 0.5)  # never an opportunity
        self.assertEqual(len(train_sft.sample_pass(ds["units"], ds["turns_by_episode"], p)["examples"]), 2)

    def test_stage_moves_at_12_and_below_4(self):
        def after(won, stage=2, n=20):
            return curriculum.next_stage(stage, [1] * won + [0] * (n - won))
        self.assertEqual([after(12), after(11), after(4), after(3)], [3, 2, 2, 1])
        self.assertEqual(after(12, n=19), 2)  # too few attempts
        self.assertEqual(curriculum.next_stage(2, [0] * 20 + [1] * 20), 3)  # only the last 20
        self.assertEqual((after(20, stage=4), after(0, stage=1)), (4, 1))

    def test_training_needs_a_finish_per_task(self):
        def rec(task, won, rejected=0):
            return {"task_name": task, "trajectory_id": "start_000", "fsm_goal_satisfied": won,
                    "rejected_total": rejected, "had_rejection": bool(rejected), "termination": "x"}
        good = [rec("add_sugar_cubes", True), rec("veggie_dip_prep", True)]
        self.assertTrue(curriculum.may_train(good, {"add_sugar_cubes", "veggie_dip_prep"}))
        self.assertFalse(curriculum.may_train(good, {"add_sugar_cubes", "alcohol_serving_prep"}))
        self.assertFalse(curriculum.may_train([rec("add_sugar_cubes", True, 1)], {"add_sugar_cubes"}))

    def test_evaluation_refuses_moved_starts(self):
        row = {"task_name": "add_sugar_cubes", "trajectory_id": START["id"], "fsm_goal_satisfied": True}
        with self.assertRaises(evaluate.EvaluationError):
            evaluate.from_live([row])


if __name__ == "__main__":
    unittest.main()
