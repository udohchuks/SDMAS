# D024 T036
import json
from pathlib import Path
import tempfile
import unittest

import curriculum
import native
import plan_check
import train_sft
from tests.test_curriculum import START, FINISH, stage_1
from tests.test_resume import write_run

native.fixture()
CUP = curriculum.scene(stage_1("alcohol_serving_prep"))["initial_state"]


class TestPlanCheck(unittest.TestCase):
    def why(self, plan, tool, args=None, agent="agent_1", posts=()):
        return plan_check.why_wrong(plan, agent, tool, args or {}, CUP, posts)

    def test_false_or_unknown_plans_are_wrong(self):
        place = ("place_on_surface", {"object_id": "cup", "support_id": "dining_table"})
        self.assertIsNone(self.why("Plan: cup -> dining_table", *place))
        self.assertEqual(self.why("", *place), "no plan")
        self.assertEqual(self.why("Plan: cup -> dining_counter", *place), "unknown ID")
        self.assertEqual(self.why("Plan: cup -> cup", *place), "placed on itself")
        # Samuel dropped the rule against listing a move that is already done.
        self.assertIsNone(self.why("Plan: cup -> dining_table; alcohol -> dining_table", *place))

    def test_first_step_must_fit_the_call(self):
        plan = "Plan: cup -> dining_table"
        self.assertEqual(self.why(plan, "place_on_object", {"object_id": "cup", "support_object_id": "decoration"}),
                         "does not fit the call")
        self.assertEqual(self.why(plan, "navigate_to_fixture", {"fixture_id": "cab"}), "does not fit the call")
        self.assertIsNone(self.why(plan, "navigate_to_fixture", {"fixture_id": "dining_table"}))
        self.assertIsNone(self.why(plan, "get_image", {"views": ["map"]}))

    def test_plan_must_not_take_what_the_partner_claimed(self):
        post = ["I will place cup on dining_table."]
        pick = ("pick_up_object", {"object_id": "cup", "source_id": "dining_table"})
        self.assertEqual(self.why("Plan: cup -> dining_table", *pick, agent="agent_0", posts=post), "claimed by the partner")
        self.assertIsNone(self.why("Plan: cup -> dining_table", *pick, agent="agent_0"))  # not read yet
        self.assertIsNone(self.why("Plan: cup -> dining_table", "get_image", posts=post))  # it already holds the cup

    def load(self, plans, calls):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curriculum.write(root / "data", 1)
            run = write_run(root, "r", START, calls)
            rows = [json.loads(l) for l in (run / "sft_turns.jsonl").read_text().splitlines()]
            (run / "sft_turns.jsonl").write_text("\n".join(json.dumps({**r, "plan": p}) for r, p in zip(rows, plans)))
            ds, _, stats = train_sft.load_collection(run, root / "data")
        return ds["units"], [sorted(t) for t in ds["turns_by_episode"].values()], stats["wrong_plans"]

    def test_wrong_plan_drops_the_step_and_its_segment(self):
        look = (FINISH[0], "get_image", {"views": ["top_view"]})
        obj, on = FINISH[2]["object_id"], FINISH[2]["support_object_id"]
        good, bad = f"Plan: {obj} -> {on}", "Plan: nothing -> nowhere"
        units, turns, wrong = self.load([bad, good], [(*look, True), (*FINISH, True)])
        self.assertEqual(([u["kind"] for u in units], turns, wrong), (["complete"], [[1]], {"unknown ID": 1}))
        # The same finish after a refused call gives a milestone segment only.
        refused = (FINISH[0], "get_image", {"views": ["map"]}, False)
        self.assertEqual([u["kind"] for u in self.load([good, good], [refused, (*FINISH, True)])[0]], ["milestone"])
        self.assertEqual(self.load([good, bad], [refused, (*FINISH, True)])[0], [])


if __name__ == "__main__":
    unittest.main()
