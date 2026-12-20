# D004 T002 W001
import unittest
from native import replay


class TestNative(unittest.TestCase):
    def test_replay(self):
        result = replay()
        self.assertIsNone(result.step_error)
        self.assertFalse(result.conflicts)
        self.assertIsNotNone(result.goal_at)

    def test_rejection(self):
        result = replay(keep_closed=True)
        self.assertIsNone(result.goal_at)
        self.assertIn("fridge", str(result.step_error).lower())
