# D006 D008 D009 D012 D019 T031
import json
from pathlib import Path
import tempfile
import unittest

import claim
import extract
import liveboard
import progress
import star
import train_sft
from tests.test_extract import clean_trace, index_of
from tests.test_star import make_call


def step(agent, tool, args=None, ok=True, step_index=0):
    """One RoboTalk trajectory row. A call it could not parse has no tool."""
    proposal = {"agent": agent, "tool": tool, "args": args or {}} if tool else {"error": "bad call"}
    return {"step_index": step_index, "agent": agent, "proposal": proposal,
            "legal": ok, "executed": ok, "sim_success": ok}


def turn(agent, tool, args=None, **extra):
    attempt = {"attempt": 0, "agent": agent, "tool": tool, "args": args or {}, "error": None}
    return {"agent": agent, "attempts": [attempt], "resolved": True,
            "reply": make_call(tool, args), **extra}


def feature():
    schemas = [{"type": "function", "function": {"name": "pick_up_object", "description": "d",
                                                 "parameters": {"type": "object", "properties": {}}}}]
    return {"agent_id": "agent_0", "image_paths": [], "tool_schemas": schemas,
            "messages": [{"role": "system", "content": "sys"},
                         {"role": "user", "content": [{"type": "text", "text": "obs"}]},
                         {"role": "assistant", "content": ""}]}


def tools_of(req):
    return [t["function"]["name"] for t in req["tool_schemas"]]


class FakeTemplate:
    """Writes tool calls in the XML form that Qwen3.5's own chat template uses."""

    def apply_chat_template(self, messages, tools=None, tokenize=False,
                            add_generation_prompt=False, enable_thinking=False):
        out = ""
        for m in messages:
            body = m["content"]
            for call in m.get("tool_calls", []):
                fn = call["function"]
                body += f"<tool_call>\n<function={fn['name']}>\n"
                body += "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in fn["arguments"].items())
                body += "</function>\n</tool_call>"
            out += f"<{m['role']}>{body}<end>"
        return out + ("<assistant>" if add_generation_prompt else "")


class TestSftFixes(unittest.TestCase):
    # --- item 1: the right reply for each step ---
    def test_turns_join_by_robot_order(self):
        # Both robots act at once: the log gives both step 0, RoboTalk writes 0 and 1.
        steps = [step("agent_0", "navigate_to_fixture", step_index=0),
                 step("agent_1", "pick_up_object", step_index=1),
                 step("agent_1", "give_space", step_index=2)]
        log = [turn("agent_1", "pick_up_object", step_index=0),
               turn("agent_0", "navigate_to_fixture", step_index=0),
               turn("agent_1", "give_space", step_index=1)]
        got = train_sft.align_turns(steps, log)
        self.assertEqual([(t["agent"], t["attempts"][-1]["tool"]) for t in got],
                         [(s["agent"], s["proposal"]["tool"]) for s in steps])

    def test_misaligned_turns_are_refused(self):
        steps = [step("agent_0", "pick_up_object")]
        with self.assertRaises(train_sft.AlignError):
            train_sft.align_turns(steps, [turn("agent_0", "give_space")])
        with self.assertRaises(train_sft.AlignError):
            train_sft.align_turns(steps, [turn("agent_0", "pick_up_object")] * 2)
        with self.assertRaises(train_sft.AlignError):
            train_sft.align_turns(steps, [])

    def _run_folder(self, root, runs):
        """Write a star.py output folder. runs = [(trajectory steps, logged turns)]."""
        trace = clean_trace()
        run, data = root / "run", root / "data"
        run.mkdir()
        scene = data / "lemon_seasoning_fish" / "t0"
        scene.mkdir(parents=True)
        (scene / "original_trajectory.json").write_text(json.dumps(
            {"composite_task": trace["composite_task"], "initial_state": trace["initial_state"]}))
        trajs, logs, boards, captured = [], [], [], []
        for ep, (steps, turns) in enumerate(runs):
            key = {"task_name": "lemon_seasoning_fish", "trajectory_id": "t0"}
            trajs.append({**key, "steps": steps})
            logs.append([{**t, "board_episode": ep} for t in turns])
            boards.append([{"agent": t["agent"],
                            "event": "post" if t["attempts"][-1]["tool"] == "communicate" else "act"}
                           for t in turns])
            captured += [{**t, "episode": ep, "task": "lemon_seasoning_fish", "trajectory_id": "t0",
                          "messages": [], "image_paths": [], "tool_schemas": []} for t in turns]
        (run / "live_sim_trajectories.jsonl").write_text("\n".join(map(json.dumps, trajs)))
        (run / "star_log.json").write_text(json.dumps(logs))
        (run / "board_log.json").write_text(json.dumps(boards))
        (run / "sft_turns.jsonl").write_text("\n".join(map(json.dumps, captured)))
        return run, data

    def test_paired_episodes_match_their_own_turns(self):
        trace = clean_trace()
        full = ([step(s["agent"], s["tool"], s["args"]) for s in trace["steps"]],
                [turn(s["agent"], s["tool"], s["args"]) for s in trace["steps"]])
        cut = index_of(trace, "pick_up_object") + 1
        short = (full[0][:cut], full[1][:cut])
        broken = (full[0], full[1][:-1])
        with tempfile.TemporaryDirectory() as tmp:
            run, data = self._run_folder(Path(tmp), [short, full, broken])
            ds, _, stats = train_sft.load_collection(run, data)
        self.assertEqual([len(r["steps"]) for r in ds["records"]], [cut, len(full[0])])
        for rec in ds["records"]:
            turns = ds["turns_by_episode"][rec["episode"]]
            for i, s in enumerate(rec["steps"]):
                self.assertEqual(liveboard.tool_call(turns[i]["reply"])[0], s["tool"])
        # The run whose logs disagree is left out and reported.
        self.assertEqual([s["trajectory"] for s in stats["skipped"]], [2])

    # --- item 2: the tool-call format the model is served with ---
    def test_target_uses_native_tool_call(self):
        ex = {"messages": [{"role": "user", "content": "obs"}], "tool_schemas": [],
              "target_text": make_call("pick_up_object", {"object_id": "lemon"})}
        prompt, full = train_sft.render_texts(FakeTemplate(), ex)
        target = full[len(prompt):]
        self.assertIn("<function=pick_up_object>", target)
        self.assertIn("<parameter=object_id>\nlemon\n", target)
        self.assertNotIn('"arguments"', target)
        with self.assertRaises(ValueError):
            train_sft.target_message("I will pick up the lemon.")

    def test_prompt_must_prefix_target(self):
        class Shifting(FakeTemplate):
            def apply_chat_template(self, messages, **kw):
                return f"{len(messages)}" + super().apply_chat_template(messages, **kw)
        ex = {"messages": [{"role": "user", "content": "obs"}],
              "target_text": make_call("give_space", {"fixture_id": "counter"})}
        with self.assertRaises(ValueError):
            train_sft.render_texts(Shifting(), ex)

    # --- item 3: task guards ---
    def test_collection_requires_named_training_tasks(self):
        self.assertEqual(star.collection_tasks(["--tasks", "add_sugar_cubes"]), ["add_sugar_cubes"])
        for bad in ([], ["--manifest", "m.json"], ["--tas", "serve_meal_juice"],
                    ["--tasks", "add_sugar_cubes", "--tas=serve_meal_juice"],
                    ["--tasks=serve_meal_juice"], ["--tasks", "prepare_coffee"],
                    ["--tasks", "add_sugar_cubes", "--resume"]):
            with self.subTest(bad), self.assertRaises(ValueError):
                star.collection_tasks(bad)

    def test_sft_refuses_development_task(self):
        for bad in ("prepare_coffee", "PrepareCoffee", "serve_meal_juice", "ServeMealJuice"):
            with self.subTest(bad), self.assertRaises(ValueError):
                train_sft.check_tasks([bad])
        train_sft.check_tasks(["add_sugar_cubes", "LemonSeasoningFish"])

    # --- item 4: board reads ---
    def test_board_reads_survive_rejected_calls(self):
        steps = [step("agent_1", "pick_up_object", ok=False),
                 step("agent_1", "communicate", {"message": "I will open the fridge."}),
                 step("agent_0", None, ok=False),
                 step("agent_0", "navigate_to_fixture")]
        events = [{"agent": "agent_1", "event": "act"}, {"agent": "agent_1", "event": "post"},
                  {"agent": "agent_0", "event": "read", "seqs": [0]},
                  {"agent": "agent_0", "event": "act"}, {"agent": "agent_0", "event": "act"}]
        # Steps 1 and 3 executed, so they become 0 and 1.
        self.assertEqual(train_sft.executed_reads(steps, events, {1: 0, 3: 1}),
                         {"agent_0": [{"before": 1, "posts": [0]}]})
        # A refused post on the last turn stays "post" in the log but was never published.
        steps.append(step("agent_1", None, ok=False))
        events.append({"agent": "agent_1", "event": "post"})
        self.assertEqual(train_sft.executed_reads(steps, events, {1: 0, 3: 1}),
                         {"agent_0": [{"before": 1, "posts": [0]}]})

    # --- item 5: mastery ---
    def test_unreachable_milestone_not_a_failure(self):
        closed = clean_trace()
        closed["steps"] = closed["steps"][:index_of(closed, "open_hinged_part")]
        opened = clean_trace()
        opened["steps"] = opened["steps"][:index_of(opened, "pick_up_object")]
        done = clean_trace()

        def reached(t):
            return star.reached_milestones(t, progress.trail(t))
        self.assertEqual(reached(closed), set())  # the fridge never opened
        self.assertEqual(reached(opened), {"lemon_retrieved"})  # nobody held the lemon
        self.assertEqual(reached(done), {"lemon_retrieved", "lemon_on_fish"})
        p = star.first_attempt_mastery([{"m": {"first_attempt": None}}, {"m": {"first_attempt": True}}])
        self.assertAlmostEqual(p["m"], 2 / 3)

    # --- item 6: prompts name read_messages only with the tool ---
    def test_read_hint_only_with_read_tool(self):
        text = "Board: 1 unread teammate post." + liveboard.READ_HINT
        for offer in (True, False):
            req = claim.adapt(feature(), text, offer)
            user = json.dumps([m for m in req["messages"] if m["role"] == "user"])
            self.assertIn("1 unread teammate post", user)
            self.assertEqual("Call read_messages" in user, offer)
            self.assertEqual("read_messages" in tools_of(req), offer)

    def test_captured_prompt_matches_model_prompt(self):
        text = "Board: 1 unread teammate post." + liveboard.READ_HINT
        for offer in (True, False):
            stored = star.attempt_request(feature(), text, offer)
            shown = star.attempt_request(feature(), text, offer, cue="CUE TEXT")
            self.assertEqual(tools_of(stored), tools_of(shown))
            self.assertIn("CUE TEXT", json.dumps(shown))
            self.assertNotIn("CUE TEXT", json.dumps(stored))
            plain = star.attempt_request(feature(), text, offer, cue="")
            self.assertEqual(stored, plain)
        retry = star.attempt_request(feature(), text, True, attempt=1, hint="HINT TEXT")
        self.assertNotIn("read_messages", tools_of(retry))
        self.assertIn("HINT TEXT", json.dumps(retry))

    # --- item 7: paired scenes ---
    def test_paired_scenes_swap_opener(self):
        rows = {"add_sugar_cubes": [{"trajectory_id": f"t{i}"} for i in range(4)],
                "prepare_coffee": [{"trajectory_id": "x"}]}
        pick = star.paired_episodes(lambda *a, **k: rows, {"add_sugar_cubes"})
        self.assertEqual([r["trajectory_id"] for r in pick()["add_sugar_cubes"]], ["t0", "t0", "t1", "t1"])
        with self.assertRaises(ValueError):
            star.paired_episodes(lambda *a, **k: rows, {"prepare_coffee"})()
        first = [star.scene_opener(7, "add_sugar_cubes", f"t{i}", 0) for i in range(20)]
        second = [star.scene_opener(7, "add_sugar_cubes", f"t{i}", 1) for i in range(20)]
        self.assertTrue(all(a != b for a, b in zip(first, second)))
        self.assertEqual(set(first), {"agent_0", "agent_1"})  # the seed varies who starts

    # --- item 8: waits cut short ---
    def test_prefix_keeps_wait_released_later(self):
        trace = clean_trace()
        ticks = extract.record(trace)["ticks"]
        opened = ticks[index_of(trace, "open_hinged_part")]
        self.assertTrue(extract._replay(dict(trace, steps=[
            s for s, t in zip(trace["steps"], ticks) if t <= 2])).blocked)
        self.assertTrue(extract._clean_prefix(trace, ticks, max(opened, 2)))
        # Without the later release, the same wait really never ends.
        stuck = dict(trace, steps=[s for s, t in zip(trace["steps"], ticks) if t <= 3])
        stuck_ticks = [t for t in ticks if t <= 3]
        self.assertFalse(extract._clean_prefix(stuck, stuck_ticks, 2))


if __name__ == "__main__":
    unittest.main()
