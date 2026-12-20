# D008 T005 W005
import json
import unittest
from extract import dedupe, example, local_view, record
from native import fixture


def failed_trace():
    trace = fixture()
    last = trace["steps"][-1]["step"]
    trace["steps"].append(dict(agent="agent_1", step=last + 1, tool="pick_up_object",
                               args={"object_id": "lemon_wedge", "source_id": "fridge"},
                               reasoning="Added by test"))
    return trace, len(trace["steps"]) - 1


def clean_trace():
    # The bundled fixture breaks RoboTalk's release protocol at step 9: the
    # request before the wait never names the release key. Name it here.
    trace = fixture()
    trace["steps"][6]["args"]["message"] = 'Tell me when the fridge is free. When done, release "fridge".'
    return trace


def index_of(trace, tool):
    return next(i for i, s in enumerate(trace["steps"]) if s["tool"] == tool)


class TestExtract(unittest.TestCase):
    def test_one_joint_record(self):
        trace = fixture()
        rec = record(trace)
        self.assertEqual(rec["steps"], trace["steps"])
        for unit in rec["units"]:
            self.assertEqual(set(unit), {"kind", "milestone", "ticks", "targets"})
            for idx in sum(unit["targets"].values(), []):
                self.assertIsInstance(idx, int)

    def test_local_view_private(self):
        trace = fixture()
        rec = record(trace)
        view = local_view(rec, "agent_1")
        own = [e for e in view if e["role"] == "own"]
        incoming = [e for e in view if e["role"] == "incoming"]
        self.assertTrue(own and incoming)
        self.assertTrue(all(trace["steps"][e["index"]]["agent"] == "agent_1" for e in own))
        self.assertTrue(all(trace["steps"][e["index"]]["tool"] == "communicate" for e in incoming))
        self.assertTrue(all(trace["steps"][e["index"]]["agent"] == "agent_0" for e in incoming))
        self.assertNotIn(index_of(trace, "open_hinged_part"), [e["index"] for e in view])

    def test_no_future_leak(self):
        trace, _ = failed_trace()
        rec = record(trace)
        for agent in ("agent_0", "agent_1"):
            for e in local_view(rec, agent):
                if e["role"] == "incoming":
                    self.assertGreater(e["tick"], e["sent"])
        unit = next(u for u in rec["units"] if u["kind"] == "handoff")
        for agent in ("agent_0", "agent_1"):
            ex = example(rec, unit, agent)
            self.assertTrue(all(e["tick"] <= unit["ticks"][1] for e in ex))

    def test_failed_episode_keeps_handoff(self):
        trace, bad = failed_trace()
        rec = record(trace)
        self.assertFalse(rec["outcome"]["complete"])
        self.assertEqual(rec["outcome"]["failed"], bad)
        unit = next(u for u in rec["units"] if u["kind"] == "handoff")
        self.assertEqual(unit["targets"], {"agent_0": [index_of(trace, "open_hinged_part")],
                                           "agent_1": [index_of(trace, "pick_up_object")]})
        for agent in ("agent_0", "agent_1"):
            self.assertNotIn(bad, [e["index"] for e in local_view(rec, agent)])
            for u in rec["units"]:
                masked = [e["index"] for e in example(rec, u, agent) if e["mask"]]
                self.assertNotIn(bad, masked)
                self.assertEqual(sorted(masked), sorted(u["targets"].get(agent, [])))

    def test_complete_success_single_unit(self):
        self.assertFalse(record(fixture())["outcome"]["complete"])
        trace = clean_trace()
        rec = record(trace)
        self.assertTrue(rec["outcome"]["complete"])
        self.assertEqual([u["kind"] for u in rec["units"]], ["complete"])
        unit = rec["units"][0]
        for agent in ("agent_0", "agent_1"):
            own = [e["index"] for e in local_view(rec, agent) if e["role"] == "own"]
            self.assertEqual(sorted(unit["targets"][agent]), sorted(own))
            ex = example(rec, unit, agent)
            self.assertFalse(any(e["mask"] for e in ex if e["role"] == "incoming"))

    def test_targets_assigned_once(self):
        trace, _ = failed_trace()
        rec = record(trace)
        self.assertGreater(len(rec["units"]), 1)
        seen = [i for u in rec["units"] for i in sum(u["targets"].values(), [])]
        self.assertEqual(len(seen), len(set(seen)))

    def test_dedup_and_reproducible(self):
        one, two = record(clean_trace()), record(clean_trace())
        self.assertEqual(json.dumps(one, sort_keys=True), json.dumps(two, sort_keys=True))
        self.assertEqual(len(dedupe([one, two])), 1)
        trace, _ = failed_trace()
        self.assertEqual(len(dedupe([one, record(trace), two])), 2)


if __name__ == "__main__":
    unittest.main()
