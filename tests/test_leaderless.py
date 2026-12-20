# D005 T001 W002
import unittest
from leaderless import build, prompt
from native import fixture


class TestLeaderless(unittest.TestCase):
    def test_native(self):
        trace = fixture()
        v = build(trace, mode="full")
        self.assertTrue(v.require_initial_communication)
        self.assertIn("coordination_phase", str(v.validator.allowed_tool_specs["communicate"]))
        self.assertIsNotNone(self.opening(v, trace).step_error)

    def opening(self, v, trace):
        step = next(s for s in trace["steps"] if s["tool"] == "open_hinged_part")
        return v.replay(dict(trace, steps=[dict(step, step=0)]))

    def test_silent_start(self):
        for agent in ("agent_0", "agent_1"):
            trace = fixture()
            if agent == "agent_1":
                a = trace["initial_state"]["agents"]
                a["agent_0"], a["agent_1"] = a["agent_1"], a["agent_0"]
                for step in trace["steps"]:
                    if step["tool"] == "open_hinged_part":
                        step["agent"] = agent
            v = build(trace)
            self.assertIsNone(v.validator.coordinator_id)
            self.assertNotIn("coordination_phase", str(v.validator.allowed_tool_specs["communicate"]))
            self.assertNotIn("leader", prompt(agent, "Serve fish"))
            self.assertIsNone(self.opening(v, trace).step_error)

    def test_contention(self):
        trace = fixture()
        steps = [dict(agent=f"agent_{i}", step=i, tool="navigate_to_fixture",
                      args={"fixture_id": "fridge"}, reasoning="Access fridge") for i in range(2)]
        result = build(trace).replay(dict(trace, steps=steps))
        self.assertTrue(result.conflicts)
