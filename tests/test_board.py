# D006 T004 W004
import unittest
from board import Board, BoardError


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.b = Board(["agent_0", "agent_1"])

    def test_no_same_tick_read(self):
        self.b.post("agent_0", "Fridge is open", tick=0)
        self.assertEqual(self.b.unread("agent_1", tick=0), 0)
        self.assertEqual(self.b.read("agent_1", tick=0), [])
        self.b.commit(tick=0)
        self.assertEqual(self.b.unread("agent_1", tick=1), 1)
        got = self.b.read("agent_1", tick=1)
        self.assertEqual([(p["sender"], p["text"], p["tick"]) for p in got],
                         [("agent_0", "Fridge is open", 0)])

    def test_order_independent(self):
        other = Board(["agent_0", "agent_1"])
        self.b.post("agent_0", "a", tick=0)
        self.b.post("agent_1", "b", tick=0)
        other.post("agent_1", "b", tick=0)
        other.post("agent_0", "a", tick=0)
        self.b.commit(tick=0)
        other.commit(tick=0)
        self.assertEqual(self.b.posts, other.posts)

    def test_independent_cursors(self):
        for tick, text in enumerate(["one", "two"]):
            self.b.post("agent_0", text, tick=tick)
            self.b.commit(tick=tick)
        self.assertEqual(self.b.unread("agent_0", tick=2), 0)
        self.assertEqual(self.b.unread("agent_1", tick=2), 2)
        self.assertEqual([p["text"] for p in self.b.read("agent_1", tick=2)], ["one", "two"])
        self.assertEqual(self.b.unread("agent_1", tick=3), 0)
        self.b.post("agent_1", "thanks", tick=3)
        self.b.commit(tick=3)
        self.assertEqual(self.b.unread("agent_0", tick=4), 1)
        self.assertEqual(self.b.cursors["agent_0"], 0)

    def test_one_read_per_tick(self):
        self.b.post("agent_0", "x", tick=0)
        self.b.commit(tick=0)
        self.b.read("agent_1", tick=1)
        with self.assertRaises(BoardError):
            self.b.read("agent_1", tick=1)
        self.assertEqual(self.b.tick, 1)
        self.b.read("agent_1", tick=2)

    def test_release_without_reading(self):
        self.b.post("agent_0", "Fridge is free now", tick=0, release="fridge")
        self.b.commit(tick=0)
        self.assertEqual(self.b.releases_for("agent_1", tick=1), [("agent_0", "fridge")])
        self.assertEqual(self.b.unread("agent_1", tick=1), 1)
        self.assertNotIn("text", self.b.releases_for("agent_1", tick=1)[0])
        self.assertEqual(self.b.releases_for("agent_0", tick=1), [])

    def test_one_action_slot(self):
        self.b.post("agent_0", "first", tick=0)
        with self.assertRaises(BoardError):
            self.b.post("agent_0", "second", tick=0)
        with self.assertRaises(BoardError):
            self.b.act("agent_0", tick=0)
        self.b.act("agent_1", tick=0)
        with self.assertRaises(BoardError):
            self.b.post("agent_1", "late", tick=0)

    def test_reset(self):
        self.b.post("agent_0", "x", tick=0, release="fridge")
        self.b.commit(tick=0)
        self.b.read("agent_1", tick=1)
        self.b.reset()
        self.assertEqual(self.b.posts, [])
        self.assertEqual(self.b.cursors, {"agent_0": 0, "agent_1": 0})
        self.assertEqual(self.b.releases_for("agent_1", tick=0), [])
        self.assertEqual(self.b.tick, 0)


if __name__ == "__main__":
    unittest.main()
