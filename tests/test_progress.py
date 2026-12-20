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

class TestAuditFixes(unittest.TestCase):
    # D007 T023 W024
    def test_message_earns_no_credit(self):
        trace = fixture()
        trace["initial_state"]["objects"]["lemon_wedge"]["location"] = "fish_plate"
        trace["steps"] = [trace["steps"][2]]  # one communicate call
        got = milestones(trace)
        self.assertTrue(got["lemon_on_fish"]["held_at_end"])
        self.assertEqual(got["lemon_on_fish"]["credited_at"], [])
        self.assertEqual(got["lemon_retrieved"]["credited_at"], [])

    def test_handoff_past_own_failure(self):
        from unittest.mock import patch
        import progress
        trace = {"steps": [{"agent": "agent_0", "tool": "open_hinged_part", "args": {}},
                           {"agent": "agent_0", "tool": "navigate_to_fixture", "args": {}},
                           {"agent": "agent_1", "tool": "pick_up_object", "args": {}}]}
        base = {"commits": [dict(index=0, agent="agent_0", tool="open_hinged_part", changes=[1]),
                            dict(index=1, agent="agent_0", tool="navigate_to_fixture", changes=[1]),
                            dict(index=2, agent="agent_1", tool="pick_up_object", changes=[1])]}

        def fake(probe):
            # Without step 0, step 1 fails first; without steps 0 and 1, step 2 fails.
            removed = [i for i, s in enumerate(probe["steps"]) if s["tool"] == "get_image"]
            if 0 not in removed:
                return {"failed": None}
            return {"failed": 1 if 1 not in removed else 2}

        with patch.object(progress, "trail", fake), \
                patch.object(progress, "_excluded", lambda: frozenset({"get_image"})):
            links = progress.handoffs(trace, base)
        self.assertEqual([(l["enabler"], l["outcome"]) for l in links], [(0, 2)])


if __name__ == "__main__":
    unittest.main()
