# D005 D008 D018 T019 W020
import json
import unittest

import delivery
import extract
import native


class TestDelivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        native.fixture()

    def test_both_speakers(self):
        cases = list(delivery.cases())
        self.assertEqual([x["agent"] for x in cases], ["agent_0", "agent_1"] * 2)
        for x in cases:
            self.assertNotEqual(x["args"]["to"], x["agent"])
        self.assertEqual(len({(x["agent"], x["args"]["message"]) for x in cases}), 4)

    def test_visibility(self):
        from robotalk.evaluation.live_sim_eval import VllmPolicy
        for post in delivery.cases():
            before, after = delivery.requests(post)
            text = post["args"]["message"]
            self.assertNotIn(text, json.dumps(VllmPolicy._request_messages(before)))
            body = json.dumps(VllmPolicy._request_messages(after))
            self.assertIn(text, body)
            self.assertIn("agent=" + post["agent"] + " tool=communicate", body)
            self.assertNotIn("await_confirmation", body)

    def test_training_mask(self):
        for post in delivery.cases():
            other = post["args"]["to"]
            action = dict(agent=other, tool="pick_up_object", args={"object_id": "sugar_cube_2"})
            unit = dict(targets={other: [1]}, ticks=[0, 1])
            unread = dict(steps=[post, action], ticks=[0, 1])
            self.assertEqual([e["role"] for e in extract.example(unread, unit, other)], ["own"])
            # D006: the robot sees the post only after it reads the board.
            rec = dict(unread, reads={other: [{"before": 1, "posts": [0]}]})
            view = extract.example(rec, unit, other)
            self.assertEqual([(e["role"], e["mask"]) for e in view], [("incoming", 0), ("own", 1)])
            self.assertEqual(view[0]["text"], post["args"]["message"])
            self.assertEqual(extract.example(rec, dict(unit, ticks=[0, 0]), other), [])

    def test_simultaneous(self):
        steps = [dict(agent=a, executed=True, proposal={"tool":"communicate"})
                 for a in ["agent_1", "agent_0"]]
        self.assertEqual(delivery.first_senders([steps]), {"agent_0", "agent_1"})
        self.assertEqual(delivery.first_senders([[steps[0]], [steps[1]]]), {"agent_1"})
        self.assertFalse(delivery.first_senders([[dict(steps[0], executed=False)]]))
