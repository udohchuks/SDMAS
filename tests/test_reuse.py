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
        # Canonical records from W016 before sharing the replay.
        for trace, expected in [
            (fixture(), "7282af2d64a788a759734a4b2b19db120bc75de34a65ba3aba7c042eb07c4e92"),
            (failed_trace()[0], "7aacf8a611dc157c326cab0a9748e9a1a18f00c77af2a2a1c17068a94dbce38c"),
            (clean_trace(), "27ceb9ad498ee3f61ff37a1dcee16f6c983c8be1a916751a076e16be796dc2cc"),
        ]:
            data = json.dumps(record(trace), sort_keys=True).encode()
            self.assertEqual(hashlib.sha256(data).hexdigest(), expected)

    def test_clean(self):
        self.assertEqual(len(replays(clean_trace())), 1)
