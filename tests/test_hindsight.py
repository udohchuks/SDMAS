# D029 T040
from collections import Counter
import unittest

import curriculum
import hindsight
import memorising
import native
import progress
from tests.test_curriculum import stage_1, trace_of

native.fixture()
CUP = stage_1("alcohol_serving_prep")  # agent_1 holds the cup, the bottle is on the table
WRONG = ("agent_1", "place_on_object", {"object_id": "cup", "support_object_id": "decoration"})
RIGHT = ("agent_1", "place_on_surface", {"object_id": "cup", "support_id": "dining_table"})
SAY = {"message": "I will place cup on decoration."}
TEXT = "Task family: X\nTask instruction: Move both.\nCurrent acting agent: agent_1"


def turn(plan="Plan: cup -> decoration"):
    return {"messages": [{"role": "system", "content": [{"type": "text", "text": "rules"}]},
                         {"role": "user", "content": [{"type": "text", "text": TEXT}, {"type": "text", "text": "\nBoard: 0"}]},
                         {"role": "assistant", "content": ""}],
            "image_paths": ["a.png"], "tool_schemas": [], "reply": "call", "plan": plan}


def found(*calls, reads=None, **kw):
    sym = trace_of(CUP, calls)
    turns = {i: turn(**kw) for i in range(len(calls))}
    return hindsight.examples("t", sym, progress.trail(sym), turns, reads or {})


class TestHindsight(unittest.TestCase):
    def test_a_wrong_place_becomes_the_goal(self):
        (ex,) = found(WRONG)
        text = ex["messages"][1]["content"]
        self.assertEqual(text[0]["text"], TEXT.replace("Move both.", "Put the cup on the decoration."))
        self.assertEqual((text[1]["text"], len(ex["messages"]), ex["target_text"], ex["task"], ex["view"]),
                         ("\nBoard: 0", 2, "call", "t", "hindsight"))

    def test_a_goal_move_or_a_finished_attempt_gives_none(self):
        self.assertEqual(found(RIGHT), [])
        again = ("agent_1", "pick_up_object", {"object_id": "cup", "source_id": "decoration"})
        self.assertEqual(found(WRONG, again, RIGHT), [])

    def test_a_robot_that_talked_gives_none(self):
        self.assertEqual(found(("agent_1", "communicate", {**SAY, "to": "agent_0"}), WRONG), [])
        self.assertEqual(found(WRONG, reads={"agent_1": [{"before": 0, "posts": []}]}), [])
        self.assertEqual(len(found(WRONG, reads={"agent_0": [{"before": 0, "posts": []}]})), 1)
        self.assertEqual(len(found(WRONG, reads={"agent_1": [{"before": 1, "posts": []}]})), 1)

    def test_putting_an_object_back_gives_none(self):
        self.assertEqual(found(
            ("agent_0", "pick_up_object", {"object_id": "decoration", "source_id": "dining_table"}),
            ("agent_0", "place_on_surface", {"object_id": "decoration", "support_id": "dining_table"})), [])

    def test_a_plan_for_another_place_gives_none(self):
        self.assertEqual(found(WRONG, plan="Plan: cup -> dining_table"), [])
        self.assertEqual(len(found(WRONG, plan="")), 1)  # runs from before the plan line

    def test_at_most_half_of_a_round(self):
        def ex(task, i, view):
            return {"task": task, "target_text": f"{view}{i}", "view": view,
                    "messages": [{"role": "user", "content": f"{view}{i}"}]}
        own = [ex(f"t{t}", i, "prevention") for t in range(12) for i in range(10)]
        extra = [ex(f"t{t}", i, "hindsight") for t in range(12) for i in range(30)]
        out = hindsight.mix(own, extra, seed=1)
        n = Counter(e["view"] for e in out)
        self.assertEqual(n["prevention"], 120)
        self.assertTrue(0 < n["hindsight"] <= 120)
        self.assertEqual(memorising.problems(out), [])
        self.assertEqual(hindsight.mix([], extra, seed=1), [])


if __name__ == "__main__":
    unittest.main()
