# D006 D018 T022 W023
import json
import unittest
import claim
import liveboard
from tests.test_look_once import feature, text


def call(name, args=None):
    return "<tool_call>\n" + json.dumps({"name": name, "arguments": args or {}}) + "\n</tool_call>"


class Script:
    """A fake model: returns scripted replies and records what it was shown."""
    def __init__(self, *replies):
        self.replies = list(replies)
        self.shown = []

    def __call__(self, board_text, offer_read):
        self.shown.append((board_text, offer_read))
        return self.replies.pop(0)


class TestLiveBoard(unittest.TestCase):
    def setUp(self):
        self.live = liveboard.LiveBoard()
        self.live.next_cycle()

    def test_post_visible_next_cycle(self):
        self.live.turn("agent_0", Script(call("communicate", {"message": "I will move A."})))
        self.assertEqual(self.live.board.unread("agent_1", self.live.tick), 0)
        self.live.next_cycle()
        self.assertEqual(self.live.board.unread("agent_1", self.live.tick), 1)
        self.assertEqual(self.live.board.unread("agent_0", self.live.tick), 0)

    def test_prompt_shows_count_not_text(self):
        self.live.turn("agent_0", Script(call("communicate", {"message": "I will move A."})))
        self.live.next_cycle()
        shown = self.live.view("agent_1")
        self.assertIn("Board: 1 unread teammate post.", shown)
        self.assertIn("read_messages", shown)
        self.assertNotIn("I will move A.", shown)
        f = feature(0)
        f["agent_id"] = "agent_1"
        out = claim.adapt(f, shown, True)
        self.assertNotIn("I will move A.", json.dumps(out["messages"]))
        self.assertIn("read_messages", [t["function"]["name"] for t in out["tool_schemas"]])
        self.assertNotIn("read_messages", [t["function"]["name"] for t in claim.adapt(f)["tool_schemas"]])

    def test_read_is_free_and_once(self):
        self.live.turn("agent_0", Script(call("communicate", {"message": "I will move A."})))
        self.live.next_cycle()
        model = Script(call("read_messages"), call("pick_up_object", {"object_id": "b"}))
        reply = self.live.turn("agent_1", model)
        self.assertEqual(liveboard.tool_call(reply)[0], "pick_up_object")
        self.assertEqual([offer for _, offer in model.shown], [True, False])
        self.assertIn("I will move A.", model.shown[1][0])
        self.assertFalse(self.live.can_read("agent_1"))
        self.live.next_cycle()
        self.assertTrue(self.live.can_read("agent_1"))
        self.assertFalse(self.live.offer_read("agent_1"))  # nothing unread: no offer
        quiet = Script(call("read_messages"))
        self.live.turn("agent_1", quiet)
        self.assertEqual([offer for _, offer in quiet.shown], [False])
        self.assertTrue(self.live.can_read("agent_1"))

    def test_read_posts_stay_in_prompt(self):
        self.live.turn("agent_0", Script(call("communicate", {"message": "I will move A."})))
        self.live.next_cycle()
        self.live.turn("agent_1", Script(call("read_messages"), call("wait_for_signal")))
        for _ in range(3):
            self.live.next_cycle()
        shown = self.live.view("agent_1")
        self.assertIn("agent_0 (cycle 0): I will move A.", shown)
        self.assertIn("Board: 0 unread teammate posts.", shown)

    def test_no_native_text_delivery(self):
        class Runtime:
            def __init__(self, agent_id):
                self.agent_id = agent_id
                self.private_history = []

            def deliver(self, step, clock=None):
                self.private_history.append(step)
        Runtime.deliver = liveboard.private_deliver(Runtime.deliver)
        reader = Runtime("agent_1")
        reader.deliver({"agent": "agent_0", "tool": "communicate", "args": {"message": "I will move A."}}, clock=1.0)
        reader.deliver({"agent": "agent_1", "tool": "communicate", "args": {"message": "I will move B."}})
        reader.deliver({"agent": "agent_1", "tool": "pick_up_object", "args": {}})
        self.assertEqual([s["args"].get("message") for s in reader.private_history], ["I will move B.", None])

    def test_release_kept(self):
        reply = self.live.turn("agent_0", Script(call("communicate", {"message": "Fridge is free.", "releases": "fridge"})))
        name, args = liveboard.tool_call(claim.broadcast(reply, "agent_0"))
        self.assertEqual((name, args["releases"], args["to"]), ("communicate", "fridge", "agent_1"))
        self.live.next_cycle()
        self.assertEqual(self.live.board.releases_for("agent_1", self.live.tick), [("agent_0", "fridge")])

    def test_turn_flow(self):
        self.live.turn("agent_0", Script(call("communicate", {"message": "I will move A."})))
        self.live.turn("agent_1", Script(call("pick_up_object", {"object_id": "b"})))
        self.assertEqual(self.live.board.slots, {("agent_0", 0), ("agent_1", 0)})
        self.live.next_cycle()
        self.live.turn("agent_1", Script(call("read_messages"), call("communicate", {"message": "I will move B."})))
        self.assertIn(("agent_1", 1), self.live.board.slots)
        self.assertEqual([e["event"] for e in self.live.events], ["post", "act", "read", "post"])

        class Base:
            def __init__(self, *a, **k):
                pass

            def ready_agents(self, *, clock):
                return ["agent_0"]
        live = liveboard.LiveBoard()
        sched = liveboard.ticking(Base, live)()
        sched.ready_agents(clock=0.0)
        sched.ready_agents(clock=1.0)
        self.assertEqual(live.tick, 1)


class TestBoardSyncFixes(unittest.TestCase):
    # D006 D018 T027
    def test_unoffered_and_repeat_read_logs_act(self):
        live = liveboard.LiveBoard()
        live.next_cycle()
        # Unoffered read (0 unread posts) still spends the slot and logs an act event.
        live.turn("agent_0", Script(call("read_messages")))
        self.assertIn(("agent_0", 0), live.board.slots)
        self.assertTrue(live.can_read("agent_0"))
        self.assertEqual(live.events, [{"tick": 0, "agent": "agent_0", "event": "act", "tool": "read_messages"}])
        # Second read in the same cycle after reading once also logs an act event.
        live.turn("agent_1", Script(call("communicate", {"message": "I will take A."})))
        live.next_cycle()
        live.turn("agent_0", Script(call("read_messages"), call("read_messages")))
        self.assertIn(("agent_0", 1), live.board.slots)
        self.assertEqual(live.events[-2:], [
            {"tick": 1, "agent": "agent_0", "event": "read", "seqs": [0]},
            {"tick": 1, "agent": "agent_0", "event": "act", "tool": "read_messages"},
        ])

    def test_invalid_post_not_published(self):
        for args in ({"message": None}, {"message": "   "}, {"message": "hi", "extra": 1}):
            live = liveboard.LiveBoard()
            live.next_cycle()
            live.turn("agent_0", Script(call("communicate", args)))
            live.next_cycle()
            self.assertEqual(live.board.posts, [])
            self.assertEqual(live.events, [{"tick": 0, "agent": "agent_0", "event": "act", "tool": "communicate"}])

    def test_deferred_post_requires_confirmation(self):
        class Runtime:
            def __init__(self, agent_id):
                self.agent_id = agent_id
                self.private_history = []

            def deliver(self, step, clock=None):
                self.private_history.append(step)

        # 1. Accepted post publishes on next_cycle.
        live = liveboard.LiveBoard(defer_posts=True)
        rt = type("RT", (Runtime,), {"deliver": liveboard.private_deliver(Runtime.deliver, live)})
        a0, a1 = rt("agent_0"), rt("agent_1")
        live.next_cycle()
        live.turn("agent_0", Script(call("communicate", {"message": "I will take A.", "releases": "fridge"})))
        self.assertEqual(live.board.pending, [])
        a0.deliver({"agent": "agent_0", "tool": "communicate", "args": {"message": "I will take A."}})
        live.next_cycle()
        self.assertEqual([(p["sender"], p["text"], p["release"]) for p in live.board.posts],
                         [("agent_0", "I will take A.", "fridge")])
        self.assertEqual(live.events, [{"tick": 0, "agent": "agent_0", "event": "post",
                                        "text": "I will take A.", "release": "fridge"}])

        # 2. Rejected post (error key from _handle_rejection) never publishes and logs act.
        live.turn("agent_1", Script(call("communicate", {"message": "Bad release.", "releases": "nope"})))
        a1.deliver({"agent": "agent_1", "tool": "communicate", "args": {"message": "Bad release."}, "error": "bad"})
        live.next_cycle()
        self.assertEqual(len(live.board.posts), 1)
        self.assertEqual(live.events[-1], {"tick": 1, "agent": "agent_1", "event": "act", "tool": "communicate"})

        # 3. Unconfirmed post is dropped and converted to act at next_cycle.
        live.turn("agent_0", Script(call("communicate", {"message": "Never delivered."})))
        live.next_cycle()
        self.assertEqual(len(live.board.posts), 1)
        self.assertEqual(live.events[-1], {"tick": 2, "agent": "agent_0", "event": "act", "tool": "communicate"})


if __name__ == "__main__":
    unittest.main()
