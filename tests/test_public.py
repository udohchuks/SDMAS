# D018 T021 W022
import json
import unittest
import claim
import delivery
import native
from tests.test_look_once import feature, text


def call(name, args):
    return "<tool_call>\n" + json.dumps({"name": name, "arguments": args}) + "\n</tool_call>"


def args_of(reply):
    body = reply.split("<tool_call>", 1)[1].split("</tool_call>", 1)[0]
    return json.loads(body)["arguments"]


class TestPublic(unittest.TestCase):
    def test_schema_has_no_recipient(self):
        native.fixture()
        post = next(delivery.cases())
        _, f = delivery.requests(post)
        comm = next(t for t in f["tool_schemas"] if t["function"]["name"] == "communicate")
        params = comm["function"]["parameters"]
        self.assertNotIn("to", params["properties"])
        self.assertNotIn("to", params.get("required", []))
        self.assertIn("message", params["properties"])
        self.assertIn("releases", params["properties"])
        self.assertNotIn("other agent", json.dumps(comm))

    def test_broadcast_fills_partner(self):
        for actor, partner in (("agent_0", "agent_1"), ("agent_1", "agent_0")):
            for extra in ({}, {"to": actor}, {"to": partner}, {"to": "all"}):
                reply = call("communicate", dict(extra, message="I will move A."))
                out = args_of(claim.broadcast(reply, actor))
                self.assertEqual(out["to"], partner)
                self.assertEqual(out["message"], "I will move A.")

    def test_prompt_says_public(self):
        for i in (0, 1):
            f = feature(0)
            f["agent_id"] = f"agent_{i}"
            system = text(claim.adapt(f)["messages"][0])
            self.assertIn("public board", system)
            self.assertNotIn("send messages only to", system)

    def test_reminder_any_recipient(self):
        native.fixture()
        post = next(delivery.cases())
        before, _ = delivery.requests(post)
        original = text(before["messages"][1])
        reader = post["args"]["to"]
        sender = post["agent"]
        for to in (sender, reader, None):
            args = {"message": "I will move A."}
            if to:
                args["to"] = to
            line = f"- agent={sender} tool=communicate args=" + json.dumps(args, separators=(",", ":"))
            note = claim.reminder(original.replace("- none", line), reader)
            self.assertIn("Your teammate says:", note)

    def test_other_tools_unchanged(self):
        for reply in (call("pick_up_object", {"object_id": "a", "source_id": "b"}),
                      "no tool call here", "<tool_call>\nnot json\n</tool_call>"):
            self.assertEqual(claim.broadcast(reply, "agent_0"), reply)


if __name__ == "__main__":
    unittest.main()
