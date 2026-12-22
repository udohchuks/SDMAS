# D025 T039
import unittest

import memorising
import train_sft


def ex(task, move, prompt):
    return {"task": task, "target_text": move, "messages": [{"role": "user", "content": prompt}]}


def wide(tasks=12, each=12):
    return [ex(f"t{t}", f"m{i}", f"p{i}") for t in range(tasks) for i in range(each)]


def runs(rates):
    """Eight attempts per start, with this many finishes."""
    return {("t", f"s{i}"): [{"finished": k < n} for k in range(8)] for i, n in enumerate(rates)}


class TestMemorising(unittest.TestCase):
    def test_a_wide_pass_has_no_problems(self):
        self.assertEqual(memorising.problems(wide()), [])

    def test_trim_limits_repeats_and_task_share(self):
        extra = [ex("t0", f"x{i}", f"q{i}") for i in range(40)] + [ex("t1", "m0", f"r{i}") for i in range(9)]
        kept = memorising.trim(wide() + extra)
        self.assertEqual(memorising.problems(kept), [])
        self.assertLessEqual(memorising.spread(kept)["t1"]["top_repeat"], 3)
        self.assertEqual(memorising.spread(kept)["t5"]["examples"], 12)

    def test_three_tasks_or_few_prompts_are_refused(self):
        self.assertTrue(any("of the pass" in p for p in memorising.problems(memorising.trim(wide(tasks=3)))))
        self.assertTrue(any("distinct prompts" in p for p in memorising.problems(wide(each=9))))
        self.assertTrue(memorising.problems([]))

    def test_only_practice_gains_means_memorising(self):
        low, high = runs([1, 1, 1]), runs([4, 4, 4])
        before = dict.fromkeys(memorising.GROUPS, low)
        self.assertTrue(memorising.verdict(before, {**before, "practised": high})["memorising"])
        self.assertFalse(memorising.verdict(before, {**before, "practised": high, "other": high})["memorising"])
        with self.assertRaises(ValueError):
            memorising.verdict(before, {**before, "layout": runs([1])})

    def test_the_check_kitchen_cannot_enter_training(self):
        memorising.check_layout([{"scene": {"layout": 11}}])
        with self.assertRaises(ValueError):
            memorising.check_layout([{"scene": {"layout": 11}}, {"scene": {"layout": 12}}])

    def test_the_pass_carries_task_names(self):
        rec = {"episode": "e", "task": "veggie_dip_prep", "outcome": {"complete": True},
               "units": [{"id": "u", "episode": "e"}]}
        self.assertEqual(train_sft.build_dataset([rec], [{}])["units"][0]["task"], "veggie_dip_prep")

    def test_the_fit_test_takes_the_largest_prompts(self):
        a, b, c = ex("t", "m", "short"), ex("t", "m", "long" * 50), {**ex("t", "m", "p"), "image_paths": ["x", "y"]}
        self.assertEqual(train_sft.largest([a, b, c], 2), [c, b])


if __name__ == "__main__":
    unittest.main()
