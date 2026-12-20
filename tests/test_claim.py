# D018 T018
import unittest
import agree
import claim
from leaderless import build
from native import fixture
from tests.test_look_once import feature, text, names


class TestClaim(unittest.TestCase):
    def test_claim_rule(self):
        f = claim.adapt(feature(1))
        system = text(f["messages"][0])
        self.assertNotIn(agree.AGREE_RULE, system)
        self.assertIn("exact object and fixture IDs", system)
        self.assertIn("without waiting for a reply", system)
        self.assertNotIn("get_image", names(f))
        self.assertIn("communicate", names(f))

    def test_mode(self):
        fixture()
        from robotalk.training.communication_profiles import get_communication_profile
        argv = claim.arguments(["--backend", "vllm"])
        profile = get_communication_profile(argv[argv.index("--communication-mode") + 1])
        self.assertFalse(profile.require_opening_protocol)
        self.assertFalse(profile.require_initial_communication)
        self.assertFalse(profile.expose_coordination_phase)
        self.assertTrue(profile.expose_wait_for_signal)
        for args in (["--communication-mode=full"], ["--communication-mode", "full"]):
            with self.assertRaises(ValueError):
                claim.arguments(args)

    def test_no_reply(self):
        trace = fixture()
        action = next(s for s in trace["steps"] if s["tool"] == "open_hinged_part")
        post = dict(step=0, agent=action["agent"], tool="communicate",
                    args={"to": "agent_1", "message": "I will open the fridge for lemon_wedge."},
                    reasoning="Share my intent")
        result = build(trace, mode=claim.MODE).replay(dict(trace, steps=[post, dict(action, step=1)]))
        self.assertIsNone(result.step_error)
        self.assertEqual([e.tool for e in result.events], ["communicate", "open_hinged_part"])

    def test_contention(self):
        trace = fixture()
        steps = [dict(step=i, agent=f"agent_{i}", tool="navigate_to_fixture",
                      args={"fixture_id": "fridge"}, reasoning="Access fridge") for i in range(2)]
        self.assertTrue(build(trace, mode=claim.MODE).replay(dict(trace, steps=steps)).conflicts)
