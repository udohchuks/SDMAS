# D006 D007 D008 D009 D012 D018 T028
import json
import unittest

import star
from sampler import Sampler, mastery
from tests.test_extract import clean_trace, failed_trace, index_of


def make_call(name, args=None):
    return "<tool_call>\n" + json.dumps({"name": name, "arguments": args or {}}) + "\n</tool_call>"


class TestStar(unittest.TestCase):
    def test_request_seed_varies(self):
        base = star.request_seed(20261220, 0, 0, "agent_0", 0)
        self.assertEqual(base, star.request_seed(20261220, 0, 0, "agent_0", 0))
        others = {
            star.request_seed(20261220, 1, 0, "agent_0", 0),
            star.request_seed(20261220, 0, 1, "agent_0", 0),
            star.request_seed(20261220, 0, 0, "agent_1", 0),
            star.request_seed(20261220, 0, 0, "agent_0", 1),
        }
        self.assertNotIn(base, others)
        self.assertEqual(len(others), 4)
        self.assertTrue(all(isinstance(s, int) and 0 <= s < 2**31 for s in {base} | others))

    def test_retry_escalation_no_prescription(self):
        shown = []
        replies = [
            make_call("pick_up_object", {"object_id": "lemon_wedge", "source_id": "fridge"}),
            make_call("pick_up_object", {"object_id": "lemon_wedge", "source_id": "fridge"}),
            make_call("pick_up_object", {"object_id": "lemon_wedge", "source_id": "fridge"}),
            make_call("open_hinged_part", {"fixture_id": "fridge"}),
        ]

        def ask(attempt, hint):
            shown.append((attempt, hint))
            return replies[attempt]

        def validate(reply):
            if "open_hinged_part" in reply:
                return None
            return "fridge.hinged must be open before pick_up_object"

        state = {
            "agents": {"agent_0": {"held_object": None}, "agent_1": {"held_object": None}},
            "objects": {"lemon_wedge": {"location": "fridge"}},
        }
        res = star.collect_turn("agent_0", ask, validate, max_retries=3,
                                composite_task="AddLemonToFish", state=state)
        self.assertTrue(res["resolved"])
        self.assertTrue(res["assisted"])
        self.assertEqual(res["hint_used"], "target_state")
        self.assertEqual(len(res["attempts"]), 4)
        self.assertIsNone(shown[0][1])
        self.assertIn("precondition", shown[1][1].lower())
        self.assertIn("fridge.hinged must be open", shown[1][1])
        self.assertIn("target state", shown[2][1].lower())
        self.assertIn("lemon_retrieved", shown[2][1])
        for _, hint in shown[1:]:
            self.assertNotIn("open_hinged_part", hint)

        # Caps at max_retries=3 when every attempt fails.
        bad = star.collect_turn("agent_0", lambda a, h: replies[0], lambda r: "still invalid",
                                max_retries=3, composite_task="AddLemonToFish", state=state)
        self.assertFalse(bad["resolved"])
        self.assertEqual(len(bad["attempts"]), 4)

    def test_dual_views_and_no_hint_leak(self):
        trace, _ = failed_trace()
        pick = index_of(trace, "pick_up_object")
        step = trace["steps"][pick]
        privileged = "SECRET_TARGET_STATE_HINT: lemon_retrieved"
        attempt_log = {
            pick: [
                {"attempt": 0, "tool": "place_on_object",
                 "args": {"object_id": "lemon_wedge", "support_object_id": "fish_plate"},
                 "error": "agent_1 must be holding lemon_wedge before placing it.",
                 "hint_level": None, "hint": None},
                {"attempt": 1, "tool": step["tool"], "args": step["args"],
                 "error": None, "hint_level": "target_state", "hint": privileged},
            ]
        }
        rec = star.build_views(trace, attempt_log, allow_recovery=True)
        pick_unit = next(u for u in rec["units"] if pick in sum(u["targets"].values(), []))
        self.assertTrue(pick_unit["assisted"])
        self.assertEqual(pick_unit["hint_used"], "target_state")
        self.assertEqual(sorted(pick_unit["views"]), ["prevention", "recovery"])

        prev = pick_unit["view_data"]["prevention"][step["agent"]]
        self.assertEqual([e["role"] for e in prev if e["role"] == "own_error"], [])
        self.assertNotIn(privileged, json.dumps(prev))
        self.assertNotIn("must be holding lemon_wedge", json.dumps(prev))
        self.assertIn(pick, [e["index"] for e in prev if e["mask"] == 1])

        reco = pick_unit["view_data"]["recovery"][step["agent"]]
        errs = [e for e in reco if e["role"] == "own_error"]
        self.assertEqual(len(errs), 1)
        self.assertEqual(errs[0]["mask"], 0)
        self.assertIn("must be holding lemon_wedge", errs[0]["error"])
        self.assertNotIn(privileged, json.dumps(reco))
        self.assertNotIn("SECRET_TARGET_STATE_HINT", json.dumps(reco))
        self.assertEqual([e["index"] for e in reco if e["mask"] == 1],
                         [e["index"] for e in prev if e["mask"] == 1])

    def test_recovery_disabled_when_disallowed(self):
        trace, _ = failed_trace()
        pick = index_of(trace, "pick_up_object")
        step = trace["steps"][pick]
        attempt_log = {
            pick: [
                {"attempt": 0, "tool": "place_on_object", "args": {},
                 "error": "not holding", "hint_level": None, "hint": None},
                {"attempt": 1, "tool": step["tool"], "args": step["args"],
                 "error": None, "hint_level": "precondition", "hint": "precondition hint"},
            ]
        }
        rec = star.build_views(trace, attempt_log, allow_recovery=False)
        pick_unit = next(u for u in rec["units"] if pick in sum(u["targets"].values(), []))
        self.assertEqual(pick_unit["views"], ["prevention"])
        self.assertNotIn("recovery", pick_unit["view_data"])

    def test_first_attempt_mastery_uninflated(self):
        episodes = [
            {"lemon_retrieved": {"first_attempt": False, "assisted": True},
             "lemon_on_fish": {"first_attempt": None, "assisted": False}},
            {"lemon_retrieved": {"first_attempt": True, "assisted": False},
             "lemon_on_fish": {"first_attempt": False, "assisted": True}},
        ]
        got = star.first_attempt_mastery(episodes)
        self.assertAlmostEqual(got["lemon_retrieved"], (1 + 1) / (2 + 2))
        self.assertAlmostEqual(got["lemon_on_fish"], (0 + 1) / (1 + 2))
        self.assertEqual(got, mastery([
            {"lemon_retrieved": False, "lemon_on_fish": None},
            {"lemon_retrieved": True, "lemon_on_fish": False},
        ]))

    def test_sampler_draws_dual_view_once(self):
        trace, _ = failed_trace()
        pick = index_of(trace, "pick_up_object")
        step = trace["steps"][pick]
        attempt_log = {
            pick: [
                {"attempt": 0, "tool": "place_on_object", "args": {},
                 "error": "not holding", "hint_level": None, "hint": None},
                {"attempt": 1, "tool": step["tool"], "args": step["args"],
                 "error": None, "hint_level": "precondition", "hint": "hint"},
            ]
        }
        rec = star.build_views(trace, attempt_log, allow_recovery=True)
        pick_unit = next(u for u in rec["units"] if pick in sum(u["targets"].values(), []))
        sampler = Sampler([pick_unit], {"lemon_retrieved": 0.25}, seed=7)
        self.assertEqual(len(sampler.units), 1)
        drawn = [sampler.draw() for _ in range(20)]
        self.assertEqual({d["unit"] for d in drawn}, {pick_unit["id"]})
        self.assertEqual({d["view"] for d in drawn}, {"prevention", "recovery"})

    def test_collection_guard_blocks_test_and_dev(self):
        star.check_collection_tasks(["add_sugar_cubes", "lemon_seasoning_fish"])
        for bad in (["cluster_items_for_clearing"], ["distribute_chicken"], ["serve_meal_juice"]):
            with self.assertRaises(ValueError):
                star.check_collection_tasks(bad)
            with self.assertRaises(ValueError):
                star.check_collection_tasks(bad, allow_dev=True)
        with self.assertRaises(ValueError):
            star.check_collection_tasks(["prepare_coffee"])
        star.check_collection_tasks(["prepare_coffee"], allow_dev=True)

    def test_summary_stats_separates_assisted(self):
        trace, _ = failed_trace()
        pick = index_of(trace, "pick_up_object")
        step = trace["steps"][pick]
        rec_assisted = star.build_views(trace, {
            pick: [
                {"attempt": 0, "tool": "place_on_object", "args": {},
                 "error": "not holding", "hint_level": None, "hint": None},
                {"attempt": 1, "tool": step["tool"], "args": step["args"],
                 "error": None, "hint_level": "target_state", "hint": "hint"},
            ]
        }, allow_recovery=True)
        rec_clean = star.build_views(clean_trace(), {}, allow_recovery=True)
        stats = star.summary_stats([rec_assisted, rec_clean])
        self.assertEqual(stats["episodes"], 2)
        self.assertEqual(stats["complete_clean"], 1)
        self.assertEqual(stats["first_attempt_units"], 2)
        self.assertEqual(stats["assisted_units"], 1)
        self.assertEqual(stats["by_kind"]["handoff"], 1)
        self.assertEqual(stats["by_kind"]["milestone"], 1)
        self.assertEqual(stats["by_kind"]["complete"], 1)
        self.assertEqual(stats["by_view"]["prevention"], 3)
        self.assertEqual(stats["by_view"]["recovery"], 1)
        self.assertEqual(stats["by_hint"]["target_state"], 1)


class TestD019AndCapture(unittest.TestCase):
    # D006 D008 D009 D019 T029
    def test_opening_cue_alternates_and_only_tick_zero(self):
        self.assertEqual([star.invited_opener(i) for i in range(4)],
                         ["agent_0", "agent_1", "agent_0", "agent_1"])
        cue = star.opening_cue("agent_0", 0, "agent_0")
        self.assertIn("public board", cue)
        self.assertIn("free to act", cue)
        self.assertNotIn("I will", cue)
        self.assertNotIn("sugar_cube", cue)
        self.assertIsNone(star.opening_cue("agent_1", 0, "agent_0"))
        self.assertIsNone(star.opening_cue("agent_0", 1, "agent_0"))

    def test_cue_excluded_from_clean_capture(self):
        req = {
            "messages": [
                {"role": "system", "content": "sys"},
                {"role": "user", "content": [{"type": "text", "text": "clean obs"}]},
                {"role": "assistant", "content": ""},
            ],
            "image_paths": ["/tmp/v.jpg"],
            "tool_schemas": [{"type": "function", "function": {"name": "communicate"}}],
        }
        rec = star.capture_record(
            episode=0, task="add_sugar_cubes", trajectory_id="traj_000000",
            tick=0, step_index=0, agent="agent_0", invited_opener="agent_0",
            clean_req=req, reply=make_call("communicate", {"message": "I will take A."}),
            resolved=True, assisted=False, hint_used=None, attempts=[],
        )
        blob = json.dumps(rec)
        self.assertNotIn("Opening turn:", blob)
        self.assertNotIn("Collection hint", blob)
        self.assertEqual(rec["image_paths"], ["/tmp/v.jpg"])
        self.assertEqual(rec["messages"][1]["content"][0]["text"], "clean obs")

    def test_build_sft_examples_masks_and_no_leak(self):
        trace, _ = failed_trace()
        pick = index_of(trace, "pick_up_object")
        step = trace["steps"][pick]
        privileged = "SECRET_HINT_DO_NOT_LEAK"
        attempt_log = {
            pick: [
                {"attempt": 0, "tool": "place_on_object", "args": {"object_id": "lemon_wedge"},
                 "error": "must be holding lemon_wedge", "hint_level": None, "hint": None},
                {"attempt": 1, "tool": step["tool"], "args": step["args"],
                 "error": None, "hint_level": "target_state", "hint": privileged},
            ]
        }
        rec = star.build_views(trace, attempt_log, allow_recovery=True)
        pick_unit = next(u for u in rec["units"] if pick in sum(u["targets"].values(), []))
        turns = {
            pick: {
                "messages": [
                    {"role": "system", "content": "sys"},
                    {"role": "user", "content": [{"type": "text", "text": "obs"}]},
                ],
                "image_paths": ["/tmp/p.jpg"],
                "tool_schemas": [],
                "reply": make_call(step["tool"], step["args"]),
            },
            index_of(trace, "open_hinged_part"): {
                "messages": [
                    {"role": "system", "content": "sys"},
                    {"role": "user", "content": [{"type": "text", "text": "door obs"}]},
                ],
                "image_paths": [],
                "tool_schemas": [],
                "reply": make_call("open_hinged_part", {"fixture_id": "fridge"}),
            },
        }
        ex_prev = star.build_sft_examples(pick_unit, turns, view="prevention")
        ex_reco = star.build_sft_examples(pick_unit, turns, view="recovery")
        self.assertTrue(len(ex_prev) >= 1)
        self.assertTrue(len(ex_reco) >= 1)
        for ex in ex_prev + ex_reco:
            self.assertNotIn(privileged, json.dumps(ex))
            self.assertNotIn("Opening turn:", json.dumps(ex))
            self.assertTrue(ex["target_text"].startswith("<tool_call>"))
        self.assertNotIn("must be holding lemon_wedge", json.dumps(ex_prev))
        self.assertIn("must be holding lemon_wedge", json.dumps(ex_reco))


if __name__ == "__main__":
    unittest.main()
