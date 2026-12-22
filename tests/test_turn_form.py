# D024 D026 D027 T035
import json
import re
from types import SimpleNamespace as NS
import unittest

import claim
import curriculum
import liveboard
import native
import serve
import star
import train_sft
import turn_form
from tests.test_sft_fixes import feature

native.fixture()
from robotalk.evaluation import live_sim_eval as live  # noqa: E402

PLAN = "Plan: cup -> dining_table; alcohol -> dining_table"


def tool(name, required, optional=()):
    return {"type": "function", "function": {"name": name, "parameters": {
        "type": "object", "properties": {p: {"type": "string"} for p in (*required, *optional)}, "required": list(required)}}}


def body(name, **args):
    return f"\n<function={name}>\n" + "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in args.items()) + "</function>\n"


class TestTurnForm(unittest.TestCase):
    PLACE = tool("place_on_surface", ("object_id", "support_id"), ("relative_position",))

    def scene(self, task="alcohol_serving_prep"):
        s = curriculum.scene(next(x for x in curriculum.load_starts() if x["task"] == task and x["stage"] == 1))["initial_state"]
        return NS(fixtures=s["fixtures"], agents={a: NS(**v) for a, v in s["agents"].items()})

    def test_names_line_links_ids_to_types(self):
        lines = claim.fact_lines(self.scene(), "agent_1").split("\n")
        self.assertEqual(lines[1], "Names: cab is the cabinet. cabinet_parent_counter is the counter. "
                                   "dining_table is the dining counter.")

    def test_facts_never_give_the_partners_place(self):
        state = self.scene()
        state.agents["agent_0"].location = "sink"
        self.assertNotIn("sink", claim.fact_lines(state, "agent_1"))

    def test_plan_form(self):
        ok = lambda s: bool(re.fullmatch(turn_form.PLAN, s))
        self.assertTrue(ok(PLAN))
        self.assertTrue(ok("Plan: a -> b; c -> d; e -> f"))
        for bad in ("", "Plan: a -> b; c -> d; e -> f; g -> h", "I think the cup should go to the table"):
            self.assertFalse(ok(bad))
        self.assertEqual(turn_form.plan_steps(PLAN), [("cup", "dining_table"), ("alcohol", "dining_table")])

    def test_call_form_needs_required_arguments_and_limits_no_choice(self):
        ok = lambda text: bool(re.fullmatch(turn_form.call_pattern(self.PLACE), text))
        self.assertTrue(ok(body("place_on_surface", object_id="cup", support_id="dining_table")))
        self.assertTrue(ok(body("place_on_surface", object_id="cup", support_id="dining_table", relative_position="left")))
        self.assertTrue(ok(body("place_on_surface", object_id="wrong_thing", support_id="nowhere")))  # the rules judge it
        self.assertFalse(ok(body("place_on_surface", object_id="cup")))
        self.assertFalse(ok(body("fly", object_id="cup", support_id="dining_table")))

    def test_every_offered_tool_can_be_called_and_ends_in_time(self):
        view = {"type": "function", "function": {"name": "get_image", "parameters": {"properties": {
            "views": {"type": "array", "items": {"type": "string", "enum": ["map", "top_view"]}}}, "required": ["views"]}}}
        self.assertTrue(re.fullmatch(turn_form.call_pattern(view), body("get_image", views='["map", "top_view"]')))
        self.assertTrue(re.fullmatch(turn_form.call_pattern(liveboard.READ_TOOL), body("read_messages")))
        talk = tool("communicate", ("message",), ("releases",))
        self.assertFalse(re.fullmatch(turn_form.call_pattern(talk), body("communicate", message="x" * 301)))

    def test_every_request_carries_the_form(self):
        sent = {}
        fake = NS(Request=lambda url, data=None, **k: sent.update(json.loads(data)), urlopen=None)
        turn_form.forced(fake).Request("http://x", data=json.dumps({"tools": [self.PLACE]}).encode(), headers={})
        form = json.loads(sent["structured_outputs"]["structural_tag"])["format"]["elements"]
        self.assertEqual([e["type"] for e in form], ["regex", "token", "or", "token"])
        self.assertEqual(len(form[2]["elements"]), 1)

    def test_prompt_asks_for_the_plan_without_an_answer(self):
        text = json.dumps(claim.adapt(feature(), "Board: 0 unread teammate posts.", False, "Right now: x"))
        self.assertEqual(text.count("Before the tool call, write one line"), 1)
        self.assertNotIn("->", turn_form.PLAN_RULE.replace("object_id -> place_id", ""))

    def test_plan_is_stored_and_trained(self):
        reply = live._GeneratedPolicyText('<tool_call>\n{"name": "give_space", "arguments": {"fixture_id": "cab"}}\n</tool_call>',
                                          reasoning_text=PLAN)
        kept = star.capture_record(episode=0, task="t", trajectory_id="x", tick=0, step_index=0, agent="agent_0",
                                   invited_opener=None, clean_req={}, reply=reply, resolved=True, assisted=False,
                                   hint_used=None, attempts=[])
        self.assertEqual(kept["plan"], PLAN)
        self.assertEqual(train_sft.target_message(kept["reply"], kept["plan"])["content"], PLAN)

    def test_both_models_get_the_same_server_settings(self):
        small, large = serve.command(), serve.command(model="Qwen/Qwen3.5-4B")
        self.assertEqual([a for a, b in zip(small, large) if a != b], ["Qwen/Qwen3.5-2B", "qwen35-2b"])


if __name__ == "__main__":
    unittest.main()
