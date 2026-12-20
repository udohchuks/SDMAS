# D009 T007 W007
import unittest
from sampler import BootstrapError, Sampler, mastery


def buffer():
    return [
        {"id": "u1", "milestones": ["door_open"], "views": ["prevention"]},
        {"id": "u2", "milestones": ["lemon_retrieved"], "views": ["prevention", "recovery"]},
        {"id": "u3", "milestones": ["door_open", "lemon_retrieved", "lemon_on_fish"], "views": ["full"]},
    ]


class TestSampler(unittest.TestCase):
    def test_mastery_smoothing(self):
        episodes = [{"door_open": True}, {"door_open": True}, {"door_open": False}]
        self.assertAlmostEqual(mastery(episodes)["door_open"], (2 + 1) / (3 + 2))

    def test_unreachable_not_counted(self):
        episodes = [{"lemon_on_fish": None}, {"lemon_on_fish": None}]
        self.assertEqual(mastery(episodes)["lemon_on_fish"], 0.5)
        self.assertEqual(mastery(episodes, previous={"lemon_on_fish": 0.7})["lemon_on_fish"], 0.7)
        mixed = [{"lemon_on_fish": None}, {"lemon_on_fish": False}]
        self.assertAlmostEqual(mastery(mixed)["lemon_on_fish"], 1 / 3)

    def test_mix_80_20(self):
        s = Sampler(buffer(), {"door_open": 0.5, "lemon_retrieved": 0.5, "lemon_on_fish": 0.5}, seed=1)
        draws = [s.draw() for _ in range(20000)]
        share = sum(d["path"] == "adaptive" for d in draws) / len(draws)
        self.assertAlmostEqual(share, 0.8, delta=0.015)

    def test_adaptive_prefers_weak(self):
        p = {"door_open": 0.9, "lemon_retrieved": 0.1, "lemon_on_fish": 0.5}
        s = Sampler(buffer(), p, seed=2, adaptive_share=1.0)
        draws = [s.draw() for _ in range(30000)]
        got = {m: sum(d["milestone"] == m for d in draws) / len(draws) for m in p}
        total = sum(1 - v for v in p.values())
        for m, v in p.items():
            self.assertAlmostEqual(got[m], (1 - v) / total, delta=0.015)

    def test_unit_drawn_once(self):
        s = Sampler(buffer(), {"door_open": 0.5, "lemon_retrieved": 0.5, "lemon_on_fish": 0.5},
                    seed=3, adaptive_share=0.0)
        draws = [s.draw() for _ in range(30000)]
        for uid in ("u1", "u2", "u3"):
            share = sum(d["unit"] == uid for d in draws) / len(draws)
            self.assertAlmostEqual(share, 1 / 3, delta=0.015)
        u2 = [d["view"] for d in draws if d["unit"] == "u2"]
        self.assertAlmostEqual(u2.count("recovery") / len(u2), 0.5, delta=0.03)

    def test_empty_buffer_stops(self):
        with self.assertRaises(BootstrapError):
            Sampler([], {}, seed=0)

    def test_draw_log(self):
        a = Sampler(buffer(), {"door_open": 0.2}, seed=7)
        b = Sampler(buffer(), {"door_open": 0.2}, seed=7)
        da = [a.draw() for _ in range(50)]
        self.assertEqual(da, [b.draw() for _ in range(50)])
        self.assertEqual(a.log, da)
        self.assertEqual(set(da[0]), {"path", "milestone", "unit", "view"})


if __name__ == "__main__":
    unittest.main()
