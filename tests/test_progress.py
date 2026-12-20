# D007 T003 W003
import unittest
from native import fixture
from progress import handoffs, milestones, trail


def index_of(trace, tool, agent=None):
    return next(i for i, s in enumerate(trace["steps"])
                if s["tool"] == tool and (agent is None or s["agent"] == agent))


def append(trace, agent, tool, args):
    last = trace["steps"][-1]["step"]
    trace["steps"].append(dict(agent=agent, step=last + 1, tool=tool, args=args, reasoning="Added by test"))
    return len(trace["steps"]) - 1


class TestProgress(unittest.TestCase):
    def test_handoff_credited(self):
        trace = fixture()
        links = handoffs(trace)
        door = index_of(trace, "open_hinged_part")
        pick = index_of(trace, "pick_up_object")
        self.assertIn((door, pick), [(l["enabler"], l["outcome"]) for l in links])
        link = next(l for l in links if l["enabler"] == door)
        self.assertEqual((link["by"], link["for"]), ("agent_0", "agent_1"))
        self.assertTrue(link["changes"])

    def test_missing_prerequisite_not_credited(self):
        trace = fixture()
        door = index_of(trace, "open_hinged_part")
        trace["steps"][door].update(tool="get_image", args={"views": ["top_view"]})
        run = trail(trace)
        self.assertIsNone(run["goal_at"])
        self.assertIsNotNone(run["failed"])
        self.assertEqual(handoffs(trace), [])

    def test_failed_action_not_credited(self):
        trace = fixture()
        bad = append(trace, "agent_1", "pick_up_object",
                     {"object_id": "lemon_wedge", "source_id": "fridge"})
        run = trail(trace)
        self.assertEqual(run["failed"], bad)
        self.assertNotIn(bad, [c["index"] for c in run["commits"]])
        links = handoffs(trace)
        used = {l["enabler"] for l in links} | {l["outcome"] for l in links}
        self.assertNotIn(bad, used)
        self.assertIn(index_of(trace, "open_hinged_part"), used)

    def test_historical_milestone_once(self):
        got = milestones(fixture())["lemon_retrieved"]
        self.assertGreater(len(got["held_at"]), 1)
        self.assertEqual(got["credited_at"], [got["held_at"][0]])
        self.assertTrue(got["held_at_end"])

    def test_persistent_condition_revoked(self):
        # RoboTalk offers no tool to lift the lemon off the plate, so the
        # removal is applied to the recorded final state (synthetic evidence).
        trace = fixture()
        run = trail(trace)
        self.assertTrue(milestones(trace, run)["lemon_on_fish"]["held_at_end"])
        run["final"]["objects"]["lemon_wedge"]["location"] = "dining_counter"
        got = milestones(trace, run)
        self.assertIsNotNone(got["lemon_on_fish"]["first_at"])
        self.assertFalse(got["lemon_on_fish"]["held_at_end"])
        self.assertTrue(got["lemon_retrieved"]["held_at_end"])

if __name__ == "__main__":
    unittest.main()
