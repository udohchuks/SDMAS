# D016 T013 W015
import unittest
from agree import AGREE_RULE, adapt, tool_quality
from look_once import RULE
from tests.test_look_once import feature, names, text


def step(tool, legal=True, reason=None, error=None, sim_error=None):
    proposal = {"error": error} if error else {"tool": tool, "args": {}}
    s = {"proposal": proposal, "legal": legal, "executed": legal, "reason": reason}
    if legal and tool not in ("communicate", "get_image", "wait_for_signal", None):
        s.update(sim_success=sim_error is None, sim_error=sim_error)
    return s


class TestAgree(unittest.TestCase):
    def test_agree_rule_added(self):
        self.assertIn(AGREE_RULE, text(adapt(feature(0))["messages"][0]))

    def test_keeps_look_once(self):
        f = adapt(feature(1))
        self.assertIn(RULE, text(f["messages"][0]))
        self.assertNotIn("get_image", names(f))

    def test_rule_names_no_leader(self):
        for word in ("coordinator", "leader", "follower", "coordination_phase", "propose"):
            self.assertNotIn(word, AGREE_RULE.lower())

    def test_tool_quality_counts(self):
        records = [{"steps": [step("communicate"), step("navigate_to_fixture"),
                              step("pick_up_object", False, "object is not reachable"),
                              step("pick_up_object"), step("get_image"),
                              step("place_object", sim_error="grasp slipped")]}]
        q = tool_quality(records)
        self.assertEqual((q["replies"], q["valid_tool_calls"]), (6, 6))
        self.assertEqual((q["physical_proposed"], q["physical_accepted"]), (4, 2))
        self.assertEqual(q["by_tool"]["pick_up_object"], {"proposed": 2, "accepted": 1})
        self.assertEqual(q["by_tool"]["place_object"], {"proposed": 1, "accepted": 0})
        self.assertEqual(q["physical_rejections"],
                         {"object is not reachable": 1, "grasp slipped": 1})

    def test_tool_quality_parse_failures(self):
        records = [{"steps": [step(None, False, "no tool", error="ValueError: no <tool_call>"), step("communicate")]}]
        q = tool_quality(records)
        self.assertEqual((q["replies"], q["valid_tool_calls"], q["physical_proposed"]), (2, 1, 0))


if __name__ == "__main__":
    unittest.main()
