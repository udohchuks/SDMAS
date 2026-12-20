# D018 T020 W021
import unittest
import claim
import delivery
import native
from tests.test_look_once import feature, text


class TestTeamPrompt(unittest.TestCase):
    def test_identity(self):
        for i in (0, 1):
            f = feature(0)
            f["agent_id"] = f"agent_{i}"
            system = text(claim.adapt(f)["messages"][0])
            self.assertIn(f"You are agent_{i}", system)
            self.assertIn(f"send messages only to agent_{1-i}", system)
            self.assertNotIn("send messages", text(f["messages"][0]))

    def test_updates(self):
        for cue in ("communicate", "blocked", "finished", "releases", "Do not repeat"):
            self.assertIn(cue, claim.RULE)

    def test_complement(self):
        self.assertIn("remaining", claim.RULE)
        self.assertIn("without waiting for a reply", claim.RULE)
        self.assertNotIn("sugar_cube", claim.RULE)

    def test_probe_identity(self):
        native.fixture()
        for post in delivery.cases():
            _, f = delivery.requests(post)
            self.assertIn("You are " + post["args"]["to"], text(f["messages"][0]))

    def test_latest_claim(self):
        native.fixture()
        post = next(delivery.cases())
        before, after = delivery.requests(post)
        self.assertNotIn("Your teammate says:", text(before["messages"][1]))
        self.assertIn("Your teammate says:", text(after["messages"][1]))
        self.assertIn("use communicate now", text(after["messages"][1]))
        prior = text(after["messages"][1]).replace("Previous executed symbolic action history:",
            'Previous executed symbolic action history:\n- agent=agent_1 tool=communicate args={"to":"agent_0","message":"I will move B."}')
        self.assertNotIn("use communicate now", claim.reminder(prior, "agent_1"))
        original = text(before["messages"][1])
        prefix = '- agent=agent_0 tool=communicate args='
        line = prefix + '{"to":"agent_1","message":"I will move A."}'
        for history in (line + ' FAILED: invalid', line.replace('agent_0', 'agent_1'),
                        line + '\n' + prefix + '{"message":"Finished moving A."}'):
            self.assertFalse(claim.reminder(original.replace('- none', history), 'agent_1'))
