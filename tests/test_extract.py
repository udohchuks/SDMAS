# D008 T005 W005
import json
import unittest
from extract import _clean_prefix, board_reads, dedupe, example, local_view, record
from native import fixture
from sampler import Sampler


def failed_trace():
    # Built on the clean trace: the bundled fixture's release error would
    # make every prefix unclean (T023).
    trace = clean_trace()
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


def board_log(trace, reads):
    """One post or act event per step; reads = {step index: [board seqs]}."""
    events = []
    for i, s in enumerate(trace["steps"]):
        if i in reads:
            events.append({"agent": s["agent"], "event": "read", "seqs": reads[i]})
        events.append({"agent": s["agent"], "event": "post" if s["tool"] == "communicate" else "act"})
    return events


def read_all(trace):
    """Each robot reads every earlier teammate post before its next step."""
    posts = [i for i, s in enumerate(trace["steps"]) if s["tool"] == "communicate"]
    reads, seen = {}, {"agent_0": set(), "agent_1": set()}
    for i, s in enumerate(trace["steps"]):
        new = [n for n, j in enumerate(posts) if j < i and trace["steps"][j]["agent"] != s["agent"]
               and n not in seen[s["agent"]]]
        if new:
            reads[i] = new
            seen[s["agent"]].update(new)
    return board_reads(trace, board_log(trace, reads))


class TestExtract(unittest.TestCase):
    def test_one_joint_record(self):
        trace = fixture()
        rec = record(trace)
        self.assertEqual(rec["steps"], trace["steps"])
        for unit in rec["units"]:
            self.assertEqual(set(unit), {"id", "kind", "milestones", "ticks", "targets", "views"})
            for idx in sum(unit["targets"].values(), []):
                self.assertIsInstance(idx, int)

    def test_local_view_private(self):
        trace = fixture()
        rec = record(trace, read_all(trace))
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
        rec = record(trace, read_all(trace))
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


class TestAuditFixes(unittest.TestCase):
    # D005 D006 D008 T023 W024
    def test_silent_trace_accepted(self):
        # No opening exchange: the first physical action comes before any message.
        trace = clean_trace()
        trace["steps"] = [s for i, s in enumerate(trace["steps"]) if i not in (2, 3)]
        rec = record(trace)
        self.assertIsNone(rec["outcome"]["failed"])
        self.assertTrue(rec["units"])

    def test_overlap_keeps_milestone(self):
        trace, _ = failed_trace()
        rec = record(trace)
        pick = index_of(trace, "pick_up_object")
        unit = next(u for u in rec["units"] if pick in sum(u["targets"].values(), []))
        self.assertEqual(unit["kind"], "handoff")
        self.assertIn("lemon_retrieved", unit["milestones"])
        named = [m for u in rec["units"] for m in u["milestones"]]
        self.assertEqual(sorted(named), ["lemon_on_fish", "lemon_retrieved"])

    def test_prefix_rejects_protocol_error(self):
        trace = fixture()  # step 9 waits on a release key nobody was told
        ticks = record(trace)["ticks"]
        self.assertFalse(_clean_prefix(trace, ticks, max(t for t in ticks if t is not None)))
        self.assertEqual(record(trace)["units"], [])
        clean = clean_trace()
        self.assertTrue(_clean_prefix(clean, record(clean)["ticks"], 6))

    def test_view_shows_read_posts_only(self):
        trace, _ = failed_trace()
        posts = [i for i, s in enumerate(trace["steps"]) if s["tool"] == "communicate"]
        first = posts[0]  # agent_0's first post
        reader = next(i for i, s in enumerate(trace["steps"]) if i > first and s["agent"] == "agent_1"
                      and s["tool"] != "communicate")
        rec = record(trace, board_reads(trace, board_log(trace, {reader: [0]})))
        incoming = [e for e in local_view(rec, "agent_1") if e["role"] == "incoming"]
        self.assertEqual([e["index"] for e in incoming], [first])
        self.assertEqual(incoming[0]["tick"], rec["ticks"][reader])
        self.assertEqual([e for e in local_view(rec, "agent_0") if e["role"] == "incoming"], [])
        self.assertEqual([e for e in local_view(record(trace), "agent_1") if e["role"] == "incoming"], [])

    def test_units_feed_sampler(self):
        # D008 D009 T023 W024
        trace, _ = failed_trace()
        rec = record(trace)
        for u in rec["units"]:
            self.assertTrue(u["id"].startswith(rec["episode"]))
            self.assertEqual(u["views"], sorted(u["targets"]))
        draw = Sampler(rec["units"], {"lemon_retrieved": 0.2}, seed=1).draw()
        self.assertIn(draw["unit"], [u["id"] for u in rec["units"]])


class TestBoardSyncFixes(unittest.TestCase):
    # D006 D008 T027
    def test_board_reads_sorts_same_tick_posts(self):
        from board import Board
        b = Board(["agent_0", "agent_1"])
        b.post("agent_1", "msg from 1", tick=0)
        b.post("agent_0", "msg from 0", tick=0)
        b.commit(0)
        seq_of = {p["sender"]: p["seq"] for p in b.posts}
        trace = {
            "steps": [
                {"step": 0, "agent": "agent_1", "tool": "communicate", "args": {"message": "msg from 1"}},
                {"step": 1, "agent": "agent_0", "tool": "communicate", "args": {"message": "msg from 0"}},
                {"step": 2, "agent": "agent_0", "tool": "get_image", "args": {"views": ["top_view"]}},
                {"step": 3, "agent": "agent_1", "tool": "get_image", "args": {"views": ["top_view"]}},
            ]
        }
        events = [
            {"tick": 0, "agent": "agent_1", "event": "post", "text": "msg from 1", "release": None},
            {"tick": 0, "agent": "agent_0", "event": "post", "text": "msg from 0", "release": None},
            {"tick": 1, "agent": "agent_0", "event": "read", "seqs": [seq_of["agent_1"]]},
            {"tick": 1, "agent": "agent_0", "event": "act", "tool": "get_image"},
            {"tick": 1, "agent": "agent_1", "event": "read", "seqs": [seq_of["agent_0"]]},
            {"tick": 1, "agent": "agent_1", "event": "act", "tool": "get_image"},
        ]
        reads = board_reads(trace, events)
        self.assertEqual(reads["agent_0"], [{"before": 2, "posts": [0]}])
        self.assertEqual(reads["agent_1"], [{"before": 3, "posts": [1]}])
        rec = dict(trace, ticks=[0, 0, 1, 1], reads=reads)
        self.assertEqual([e["text"] for e in local_view(rec, "agent_0") if e["role"] == "incoming"],
                         ["msg from 1"])
        self.assertEqual([e["text"] for e in local_view(rec, "agent_1") if e["role"] == "incoming"],
                         ["msg from 0"])

    def test_prefix_rejects_blocked_wait(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import extract
        trace = clean_trace()
        ticks = [0] * len(trace["steps"])
        blocked = SimpleNamespace(step_error=None, conflicts=[], protocol=[], blocked=["agent_0"])
        with patch.object(extract, "_replay", lambda probe: blocked):
            self.assertFalse(_clean_prefix(trace, ticks, 0))


if __name__ == "__main__":
    unittest.main()
