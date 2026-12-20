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
            self.assertIn(f"Your teammate is agent_{1-i}", system)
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

    def test_no_claim_injection(self):
        native.fixture()
        post = next(delivery.cases())
        before, after = delivery.requests(post)
        for f in (before, after):
            self.assertNotIn("Your teammate says:", text(f["messages"][1]))
            self.assertNotIn("use communicate now", text(f["messages"][1]))
        self.assertFalse(hasattr(claim, "reminder"))
