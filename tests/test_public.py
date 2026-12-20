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

    def test_no_text_injection(self):
        native.fixture()
        post = next(delivery.cases())
        before, _ = delivery.requests(post)
        original = text(before["messages"][1])
        reader, sender = post["args"]["to"], post["agent"]
        line = f"- agent={sender} tool=communicate args=" + json.dumps({"message": "I will move A."}, separators=(",", ":"))
        f = feature(0)
        f["agent_id"] = reader
        f["messages"][1]["content"] = [{"type": "text", "text": original.replace("- none", line)}]
        out = text(claim.adapt(f)["messages"][1])
        self.assertNotIn("Your teammate says:", out)
        self.assertNotIn("use communicate now", out)

    def test_history_has_no_recipient(self):
        native.fixture()
        post = next(delivery.cases())
        before, _ = delivery.requests(post)
        original = text(before["messages"][1])
        history = ('- agent=agent_0 tool=communicate args={"to":"agent_1","message":"I will move A."}\n'
                   '- agent=agent_1 tool=communicate args={"message":"I will move B.","to":"agent_0","releases":"x"}\n'
                   '- agent=agent_0 tool=navigate_to_fixture args={"fixture_id":"to"}')
        f = feature(0)
        f["agent_id"] = "agent_1"
        f["messages"][1]["content"] = [{"type": "text", "text": original.replace("- none", history)}]
        out = text(claim.adapt(f)["messages"][1])
        self.assertNotIn('"to"', out.replace('"fixture_id":"to"', ""))
        self.assertIn('args={"message":"I will move A."}', out)
        self.assertIn('args={"message":"I will move B.","releases":"x"}', out)
        self.assertIn('"fixture_id":"to"', out)

    def test_other_tools_unchanged(self):
        for reply in (call("pick_up_object", {"object_id": "a", "source_id": "b"}),
                      "no tool call here", "<tool_call>\nnot json\n</tool_call>"):
            self.assertEqual(claim.broadcast(reply, "agent_0"), reply)
        comm = call("communicate", {"message": "hi"})
        self.assertEqual(claim.broadcast(comm, None), comm)
        bad = "<tool_call>\n" + json.dumps({"name": "communicate", "arguments": "hi"}) + "\n</tool_call>"
        self.assertEqual(claim.broadcast(bad, "agent_0"), bad)


class TestBroadcastFixes(unittest.TestCase):
    # D018 T024 W025
    def test_keeps_metadata(self):
        class Policy(str):
            def __new__(cls, value, reasoning_text=""):
                out = super().__new__(cls, value)
                out.reasoning_text = reasoning_text
                out.parser_recovery = ""
                return out
        reply = Policy('<tool_call>{"name":"communicate","arguments":{"message":"I will move A."}}</tool_call>',
                       reasoning_text="why")
        out = claim.broadcast(reply, "agent_0")
        self.assertIs(type(out), Policy)
        self.assertEqual((out.reasoning_text, out.parser_recovery), ("why", ""))
        self.assertIn('"to": "agent_1"', out)

    def test_every_tool_call(self):
        call = '<tool_call>{"name":"communicate","arguments":{"message":"m%d"}}</tool_call>'
        out = claim.broadcast("a " + call % 1 + " b " + call % 2 + " c", "agent_1")
        self.assertEqual(out.count('"to": "agent_0"'), 2)
        self.assertTrue(out.startswith("a ") and out.endswith(" c"))

    def test_malformed_arguments_unchanged(self):
        for bad in ("[]", '""', "0", "false", "null"):
            reply = '<tool_call>{"name":"communicate","arguments":%s}</tool_call>' % bad
            self.assertEqual(claim.broadcast(reply, "agent_0"), reply)

    def test_history_hiding_parses_json(self):
        line = '- agent=agent_0 tool=communicate args={"message":"say \\"to\\": \\"x\\" now","to":"agent_1"} FAILED: no'
        self.assertEqual(claim._strip(line),
                         '- agent=agent_0 tool=communicate args={"message":"say \\"to\\": \\"x\\" now"} FAILED: no')
        for text in ('Notes: tool=communicate "to": "agent_1"',
                     '- agent=agent_0 tool=communicate args=not json "to": "agent_1"'):
            self.assertEqual(claim._strip(text), text)


if __name__ == "__main__":
    unittest.main()
