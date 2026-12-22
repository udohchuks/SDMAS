# D022 T033
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import native
import claim
import star
from tests.test_sft_fixes import feature
from tests.test_star import make_call

native.fixture()
from robotalk.evaluation import live_sim_eval as live  # noqa: E402


def state(a=None, b=None):
    return NS(fixtures={"dining_table": {"fixture_type": "dining_counter"}, "counter": {"fixture_type": "counter"}},
              agents={"agent_1": NS(held_object=b, location="dining_table"), "agent_0": NS(held_object=a, location="cup")})


def fake_mirror(self, *args, **kwargs):
    self.runtime_state = state(b="cup")
    self.validator = NS(composite_task="AlcoholServingPrep")


class TestHolding(unittest.TestCase):
    LINE = "Right now: you hold cup and are at dining_table. agent_0 holds nothing."

    def play(self, module, argv):
        """Run one module's main() with a scripted model. Returns the prompts it sent."""
        sent = []

        def generate(policy, request):
            sent.append(json.dumps(request["messages"]))
            return make_call("get_image", {"views": ["top_view"]})

        def episode():
            live.FsmMirror()
            policy = object.__new__(live.VllmPolicy)
            live.VllmPolicy.generate(policy, dict(feature(), agent_id="agent_1", step_index=0,
                                                  task_name="alcohol_serving_prep", trajectory_id="start_038"))

        with patch.object(live, "main", episode), patch.object(live.VllmPolicy, "generate", generate), \
                patch.object(live.FsmMirror, "__init__", fake_mirror), patch.object(sys, "argv", argv):
            module.main()
        return sent

    def test_every_live_prompt_says_what_each_robot_holds(self):
        with tempfile.TemporaryDirectory() as tmp:
            sent = self.play(claim, ["claim.py", "--output-dir", tmp])
        self.assertTrue(sent)
        self.assertTrue(all(self.LINE in s for s in sent))

    def test_line_follows_the_current_state(self):
        self.assertEqual(claim.fact_lines(state(b="cup"), "agent_1").split("\n")[0], self.LINE)
        self.assertEqual(claim.fact_lines(state(a="alcohol"), "agent_0").split("\n")[0],
                         "Right now: you hold alcohol and are at no fixture. agent_1 holds nothing.")
        self.assertIsNone(claim.fact_lines(None, "agent_0"))

    def test_line_is_in_the_stored_training_prompt(self):
        with tempfile.TemporaryDirectory() as tmp:
            sent = self.play(star, ["star.py", "--tasks", "alcohol_serving_prep", "--output-dir", tmp])
            stored = json.loads((Path(tmp) / "sft_turns.jsonl").read_text(encoding="utf8"))
        self.assertTrue(all(s.count(self.LINE) == 1 for s in sent))
        self.assertEqual(json.dumps(stored["messages"]).count(self.LINE), 1)


if __name__ == "__main__":
    unittest.main()
