# D001 D008 D009 D012 T030
import unittest

import sampler
import star
import train_sft
from tests.test_extract import clean_trace, failed_trace, index_of


def make_turn(step_index, reply):
    return {
        "messages": [
            {"role": "system", "content": "sys"},
            {"role": "user", "content": [{"type": "text", "text": "obs"}]},
        ],
        "image_paths": [],
        "tool_schemas": [],
        "reply": reply,
        "step_index": step_index,
    }


class TestTrainSft(unittest.TestCase):
    def test_build_dataset_dedup_and_sealed_guard(self):
        trace = clean_trace()
        sealed_rec = {"task": "serve_meal_juice", "episode": "x", "units": []}
        with self.assertRaises(ValueError):
            train_sft.check_tasks(["serve_meal_juice"])
        with self.assertRaises(ValueError):
            train_sft.check_records([sealed_rec])

        r1 = star.build_views(trace, {}, allow_recovery=True)
        r2 = star.build_views(trace, {}, allow_recovery=True)
        turns = {i: make_turn(i, f"<tool_call>{i}</tool_call>") for i in range(len(trace["steps"]))}
        ds = train_sft.build_dataset([r1, r2], [turns, turns])
        self.assertEqual(len(ds["records"]), 1)
        self.assertEqual(len(ds["units"]), len(r1["units"]))

    def test_adaptive_pass_draws_and_logs(self):
        trace, _ = failed_trace()
        pick = index_of(trace, "pick_up_object")
        step = trace["steps"][pick]
        r_part = star.build_views(trace, {
            pick: [
                {"attempt": 0, "tool": "place_on_object", "args": {}, "error": "not holding",
                 "hint_level": None, "hint": None},
                {"attempt": 1, "tool": step["tool"], "args": step["args"], "error": None,
                 "hint_level": "precondition", "hint": "hint"},
            ]
        }, allow_recovery=True)
        r_clean = star.build_views(clean_trace(), {}, allow_recovery=True)
        turns_p = {i: make_turn(i, f"<tool_call>p{i}</tool_call>") for i in range(len(trace["steps"]))}
        turns_c = {i: make_turn(i, f"<tool_call>c{i}</tool_call>") for i in range(len(clean_trace()["steps"]))}
        ds = train_sft.build_dataset([r_part, r_clean], [turns_p, turns_c])
        p = {"lemon_retrieved": 0.2, "lemon_on_fish": 0.8}
        batch = train_sft.sample_pass(ds["units"], ds["turns_by_episode"], p, seed=42)
        self.assertEqual(len(batch["draw_log"]), len(ds["units"]))
        self.assertTrue(batch["examples"])
        self.assertTrue(all(d["path"] in ("adaptive", "uniform") for d in batch["draw_log"]))

    def test_loss_mask_supervises_target_only(self):
        prompt_ids = [10, 11, 12, 13]
        full_ids = [10, 11, 12, 13, 20, 21, 22]
        labels = train_sft.build_labels(full_ids, prompt_len=len(prompt_ids))
        self.assertEqual(labels, [-100, -100, -100, -100, 20, 21, 22])
        with self.assertRaises(ValueError):
            train_sft.build_labels(prompt_ids, prompt_len=len(prompt_ids))

    def test_empty_buffer_raises_bootstrap_error(self):
        with self.assertRaises(sampler.BootstrapError):
            train_sft.sample_pass([], {}, {}, seed=0)

    def test_lora_config_matches_methodology(self):
        cfg = train_sft.DEFAULT_LORA
        self.assertEqual(cfg["r"], 16)
        self.assertEqual(cfg["lora_alpha"], 32)
        self.assertAlmostEqual(cfg["lora_dropout"], 0.05)
        self.assertAlmostEqual(train_sft.DEFAULT_LR, 1e-4)
        self.assertEqual(train_sft.ADAPTIVE_SHARE, 0.8)


if __name__ == "__main__":
    unittest.main()
