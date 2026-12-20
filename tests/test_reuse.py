# D007 D008 T015 W017
import hashlib
import json
import unittest
from unittest.mock import patch

from tests.test_extract import clean_trace, failed_trace, fixture, record


def replays(trace):
    from robotalk.tasks.shared.concurrent_fsm import ConcurrentTaskValidator
    original = ConcurrentTaskValidator.replay
    seen = []

    def count(self, episode):
        seen.append(episode)
        return original(self, episode)

    with patch.object(ConcurrentTaskValidator, "replay", count):
        record(trace)
    return seen


class TestReuse(unittest.TestCase):
    def test_single_base(self):
        trace, _ = failed_trace()
        calls = replays(trace)
        self.assertEqual(calls.count(trace), 1)
        self.assertTrue(any(len(c["steps"]) < len(trace["steps"]) for c in calls))
        self.assertTrue(any(len(c["steps"]) == len(trace["steps"]) and c != trace for c in calls))

    def test_same_targets(self):
        # Canonical records, re-baselined by W024 after the T023 record format
        # (unit ids, milestone lists, board reads, clean-prefix checks).
        for trace, expected in [
            (fixture(), "e8d57fd4f7f1f3d612e0eb9821dc1bd5acc5f84a69111ff6c9e9269e8e1a5c95"),
            (failed_trace()[0], "e5ffeaa302b410d21bc1adad9750071dcd2247ce092963f68d9002e027035441"),
            (clean_trace(), "4f213feb434633488a1bd95d56137cf5fbed5d747397142286c287f159a76c69"),
        ]:
            data = json.dumps(record(trace), sort_keys=True).encode()
            self.assertEqual(hashlib.sha256(data).hexdigest(), expected)

    def test_clean(self):
        self.assertEqual(len(replays(clean_trace())), 1)
