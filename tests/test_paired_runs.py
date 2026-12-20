"""D013 D016 T016. Reproduce paired scores from the retained simulator evidence."""
import json
import unittest
from collections import Counter

import agree
import bench


class TestPairedRuns(unittest.TestCase):
    def setUp(self):
        self.runs = []
        for name in ("leaderless-look", "leaderless-agree"):
            path = bench.ROOT / ("2026-12-20-" + name)
            records = [json.loads(line) for line in (path / "trajectories.jsonl").read_text(encoding="utf8").splitlines()]
            self.runs.append((path, records))

    def test_paired_scenes(self):
        split = json.loads(bench.SPLIT.read_text())
        expected = set(split["train"] + split["development"])
        pairs = []
        for _, records in self.runs:
            self.assertEqual({r["task_name"] for r in records}, expected)
            self.assertEqual({r["communication_mode"] for r in records}, {"intermediate"})
            pairs.append(Counter((r["task_name"], r["trajectory_id"], r["pass_index"]) for r in records))
            self.assertEqual(len(pairs[-1]), len(records))
        self.assertEqual(*pairs)

    def test_scores(self):
        for path, records in self.runs:
            self.assertEqual(bench.score(records), json.loads((path / "scores.json").read_text()))

    def test_tool_counts(self):
        for path, records in self.runs:
            manifest = json.loads((path / "manifest.json").read_text(encoding="utf8"))
            self.assertTrue(all(r["steps"] for r in records))
            self.assertEqual(agree.tool_quality(records), manifest["tool_quality"])
