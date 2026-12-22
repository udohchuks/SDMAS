# D023 T034
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import native
import curriculum
import extract
import progress
import resume
import serve
import star
import train_sft
from tests.test_curriculum import START, FINISH, stage_1
from tests.test_sft_fixes import feature, step, turn
from tests.test_star import make_call

native.fixture()
from robotalk.evaluation import live_sim_eval as live  # noqa: E402

LOOK = ("agent_0", "get_image", {"views": ["top_view"]})
CUP = stage_1("alcohol_serving_prep")  # start_038: agent_1 holds the cup


def initial(start):
    s = curriculum.scene(start)
    return {"composite_task": s["composite_task"], "initial_state": s["initial_state"]}


def full_task(task):
    spec = curriculum.spec_of(task)
    return {"composite_task": spec["composite_task"], "initial_state": spec["initial_state"]}


def write_run(root, name, start, calls):
    """One star.py folder with one attempt. calls = [(agent, tool, args, ran)]."""
    run = root / name
    run.mkdir()
    key = {"task_name": start["task"], "trajectory_id": start["id"]}
    turns = [turn(a, t, k, board_episode=0) for a, t, k, _ in calls]
    steps = [{**step(a, t, k, ok), "reason": None if ok else "agent_1 cannot pick up a second object while already holding x"}
             for a, t, k, ok in calls]
    (run / "live_sim_trajectories.jsonl").write_text(json.dumps({**key, "steps": steps, "fsm_goal_satisfied": False}))
    (run / "star_log.json").write_text(json.dumps([turns]))
    (run / "board_log.json").write_text(json.dumps([[{"agent": a, "event": "act"} for a, *_ in calls]]))
    (run / "sft_turns.jsonl").write_text("\n".join(json.dumps(
        {**t, "episode": 0, "task": start["task"], "trajectory_id": start["id"], "messages": [],
         "image_paths": [], "tool_schemas": [], "reply": make_call(c[1], c[2])}) for t, c in zip(turns, calls)))
    return run


class TestResume(unittest.TestCase):
    PICK = ("agent_0", "pick_up_object", {"object_id": "sugar_cube_1", "source_id": "dining_counter"})

    def steps(self, *calls):
        return [{**step(a, t, k, ok), "reason": None if ok else "refused"} for a, t, k, ok in calls]

    def test_failure_is_the_first_refused_call(self):
        task = full_task("add_sugar_cubes")
        keep, refused = resume.failure_point(task, self.steps(
            (*LOOK, True), (*self.PICK, True), (*LOOK, True), (*self.PICK, False), (*LOOK, True)))
        self.assertEqual(keep, [0, 1])  # just after the milestone, the look after it is dropped
        self.assertEqual((refused["agent"], refused["tool"]), ("agent_0", "pick_up_object"))

    def test_failure_after_eight_calls_without_progress(self):
        task = full_task("add_sugar_cubes")
        late = ("agent_1", "pick_up_object", {"object_id": "sugar_cube_2", "source_id": "dining_counter"}, True)
        keep, refused = resume.failure_point(task, self.steps((*self.PICK, True), *[(*LOOK, True)] * 8, late))
        self.assertEqual((keep, refused), ([0], None))
        keep, _ = resume.failure_point(task, self.steps((*self.PICK, True), *[(*LOOK, True)] * 7, late))
        self.assertEqual(keep, list(range(9)))
        self.assertEqual(resume.failure_point(initial(START), self.steps(*[(*LOOK, True)] * 8)), ([], None))

    def test_hint_states_facts_and_never_a_move(self):
        state = initial(CUP)["initial_state"]
        refused = {"agent": "agent_1", "tool": "close_hinged_part",
                   "reason": "HeldObjectSemanticValidationError: agent_1 must place cup before using close_hinged_part."}
        self.assertEqual(resume.hint(1, "AlcoholServingPrep", state, refused), "Not done yet: cup is not at dining_table.")
        self.assertEqual(resume.hint(2, "AlcoholServingPrep", state, refused),
                         "Not done yet: cup is not at dining_table. "
                         "In an earlier try close_hinged_part was refused: agent_1 still holds cup.")
        self.assertIsNone(resume.hint(0, "AlcoholServingPrep", state, refused))
        for reason in ("NavigationSemanticValidationError: agent_0 is at dining_table and must use navigate_to_fixture "
                       "to reach one of cab, cabinet_parent_counter before using give_space.",
                       "something new: agent_0 must use navigate_to_fixture first"):
            with self.subTest(reason):
                fact = resume.why_refused(reason)
                self.assertNotIn("must", fact)
                self.assertNotIn("navigate", fact)

    def play(self, items, replies, tmp):
        """star.main() on a resume plan with a scripted model. Returns prompts, stored turns and the budget credit."""
        sent, credit = [], []
        state = NS(objects={}, fixtures={}, agents={"agent_0": NS(held_object=None, location=None), "agent_1": NS(held_object="cup", location=None)})
        snap = initial(CUP)["initial_state"]

        def mirror(self, *a, **k):
            self.runtime_state, self.validator = state, NS(composite_task="AlcoholServingPrep")

        def generate(policy, request):
            sent.append(json.dumps(request["messages"]))
            return replies.pop(0)

        def main():
            rows = live._manifest_episodes({"trajectory_ids_by_task": {"alcohol_serving_prep": ["start_038", "start_039"]}},
                                           cohort_split=None, episodes_per_task=None)["alcohol_serving_prep"]
            for row in rows:
                live.FsmMirror()
                policy = object.__new__(live.VllmPolicy)
                credit.append((row["trajectory_id"], policy.replay_call_count))
                for n in range(2):
                    board.next_cycle()
                    live.VllmPolicy.generate(policy, dict(feature(), agent_id="agent_1", step_index=n,
                                                          task_name="alcohol_serving_prep", trajectory_id=row["trajectory_id"]))

        plan = Path(tmp) / "plan.json"
        plan.write_text(json.dumps(items))
        import liveboard
        board = liveboard.LiveBoard(defer_posts=True)
        out = Path(tmp) / "out"
        with patch.object(live, "main", main), patch.object(live.VllmPolicy, "generate", generate), \
                patch.object(live.FsmMirror, "__init__", mirror), \
                patch.object(live.FsmMirror, "validate_cycle_preconditions", lambda self, c: {}), \
                patch.object(progress, "snapshot", lambda s: snap if s is state else s), \
                patch.object(liveboard, "LiveBoard", lambda **k: board), \
                patch.object(sys, "argv", ["star.py", "--tasks", "alcohol_serving_prep", "--resume-plan", str(plan),
                                           "--max-retries", "0", "--output-dir", str(out)]):
            star.main()
        stored = [json.loads(l) for l in (out / "sft_turns.jsonl").read_text(encoding="utf8").splitlines()]
        return sent, stored, credit, (out / resume.PLAN).exists()

    def item(self, replay=(), level=2):
        return {"task": "alcohol_serving_prep", "trajectory_id": "start_038", "source_run": "x", "source_episode": 0,
                "level": level, "replay": {"agent_1": [{"reply": r, "read": False} for r in replay]} if replay else {},
                "refused": {"agent": "agent_1", "tool": "open_hinged_part", "reason": "agent_1 must place cup before using it"}}

    def test_resumed_run_replays_then_hints(self):
        look, place = make_call("get_image", {"views": ["map"]}), make_call("place_on_surface", {"object_id": "cup", "support_id": "dining_table"})
        with tempfile.TemporaryDirectory() as tmp:
            sent, stored, credit, marked = self.play([self.item([look])], [place], tmp)
        self.assertEqual(credit, [("start_038", 1)])  # replayed calls are free
        self.assertEqual([s["reply"] for s in stored], [look, place])
        self.assertEqual(len(sent), 1)  # the model is asked only after the replay
        self.assertIn("Not done yet: cup is not at dining_table.", sent[0])
        self.assertIn("agent_1 still holds cup", sent[0])
        self.assertTrue(marked)

    def test_hint_never_enters_the_training_prompt(self):
        look = make_call("get_image", {"views": ["map"]})
        with tempfile.TemporaryDirectory() as tmp:
            sent, stored, _, _ = self.play([self.item()], [look, look], tmp)
        self.assertTrue(all("Not done yet" in s for s in sent))
        self.assertEqual(sum("still holds cup" in s for s in sent), 1)  # the old refusal is told once
        self.assertNotIn("Not done yet", json.dumps([s["messages"] for s in stored]))
        self.assertNotIn("earlier try", json.dumps([s["messages"] for s in stored]))
        self.assertEqual({s["hint_used"] for s in stored}, {"resume_level_2"})

    def test_plan_skips_finished_and_resumed_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curriculum.write(root / "data", 1)
            run = write_run(root, "a", CUP, [(*LOOK, True), ("agent_1", "pick_up_object", {"object_id": "alcohol", "source_id": "dining_table"}, False)])
            items = resume.plan_run(run, root / "data", 2)
            self.assertEqual([(i["trajectory_id"], i["replay"], i["refused"]["tool"]) for i in items],
                             [(CUP["id"], {}, "pick_up_object")])
            (run / resume.PLAN).write_text("[]")
            with self.assertRaises(ValueError):
                resume.plan_run(run, root / "data", 2)
        items = [{"trajectory_id": s, "n": n} for s in "ab" for n in range(3)]
        self.assertEqual([(i["trajectory_id"], i["n"]) for i in resume.spread(items, 3)], [("a", 0), ("a", 1), ("b", 0)])

    def test_only_whole_clean_joined_tries_train(self):
        look = ("agent_1", "get_image", {"views": ["top_view"]})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curriculum.write(root / "data", 1)
            for name, calls in (("clean", [(*look, True), (*FINISH, True)]),
                                ("refused", [(*look, False), (*FINISH, True)]),
                                ("unfinished", [(*look, True)])):
                run = write_run(root, name, START, calls)
                (run / resume.PLAN).write_text("[]")
                ds, p, _ = train_sft.load_collection(run, root / "data")
                with self.subTest(name):
                    self.assertEqual([u["kind"] for u in ds["units"]], ["complete"] if name == "clean" else [])
                    self.assertEqual(p, {})  # hinted tries say nothing about mastery

    def test_gate_counts_hinted_finishes_and_stages_do_not(self):
        rec = lambda task, won: {"task_name": task, "trajectory_id": "start_000", "fsm_goal_satisfied": won,
                                 "rejected_total": 0, "had_rejection": False, "termination": "x"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tasks = ("add_sugar_cubes", "veggie_dip_prep", "alcohol_serving_prep")
            for name, wins in (("plain", (1, 1, 0)), ("hinted", (0, 0, 1))):
                (root / name).mkdir()
                (root / name / "live_sim_trajectories.jsonl").write_text(
                    "\n".join(json.dumps(rec(t, bool(w))) for t, w in zip(tasks, wins)))
            (root / "hinted" / resume.PLAN).write_text("[]")
            plain, hinted = curriculum.load_runs([root / "plain", root / "hinted"])
        self.assertEqual((len(plain), len(hinted)), (3, 3))
        self.assertFalse(curriculum.may_train(plain, tasks))
        self.assertTrue(curriculum.may_train(plain + hinted, tasks))

    def test_training_pictures_match_the_server(self):
        processor = NS(image_processor=NS(size=None))
        train_sft.served_picture_size(processor)
        size = processor.image_processor.size
        self.assertIn(f'{{"min_pixels":{size["shortest_edge"]},"max_pixels":{size["longest_edge"]}}}', serve.command())

    def test_level_falls_at_12_and_rises_below_4(self):
        after = lambda level, won: resume.next_level(level, [1] * won + [0] * (20 - won))
        self.assertEqual([after(2, 12), after(2, 11), after(1, 12), after(1, 3), after(2, 0), after(0, 20)],
                         [1, 2, 0, 2, 2, 0])
        self.assertEqual(resume.next_level(2, [1] * 19), 2)


if __name__ == "__main__":
    unittest.main()
