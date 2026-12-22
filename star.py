"""STaR-style simulator-guided retry collection and dual-view extraction (D008 D009).

Implements METHODOLOGY.md section 3 without modifying pinned RoboTalk (D004):
- Varied per-request seeds fix RoboTalk's constant request seed during exploration.
- Collection-only retries escalate from the violated precondition to unsatisfied
  milestone state, without prescribing tool calls or touching sealed test tasks.
- Verified corrections emit one joint unit with eligible `prevention` (clean, no
  error, no hint) and `recovery` (ordinary error masked at 0, correction at 1,
  no hint) views so Sampler draws the unit once.
"""
# D006 D007 D008 D009 D012 D018 D019 T028 T031 W032
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import threading
from unittest.mock import patch

import claim
import extract
import liveboard
import look_once
import progress
import sampler
import turn_form

SPLIT = Path(__file__).resolve().parent / "splits" / "sdmas_5_1_3.json"
DEFAULT_MAX_RETRIES = 3
DEFAULT_SEED = 20261220
_HINT_RANK = {None: 0, "precondition": 1, "target_state": 2}
_TLS = threading.local()


def request_seed(base_seed, episode, turn, agent, retry):
    """Deterministic 31-bit seed that varies across rollouts, turns, agents, and retries."""
    digest = hashlib.sha256(f"{base_seed}|{episode}|{turn}|{agent}|{retry}".encode("utf8")).digest()
    return int.from_bytes(digest[:4], "big") & 0x7FFFFFFF


def check_collection_tasks(tasks, allow_dev=False):
    """Refuse sealed test tasks always, and the development task unless allowed."""
    split = json.loads(SPLIT.read_text(encoding="utf8"))
    sealed = set(split["test"])
    dev = set(split["development"])
    given = set(tasks)
    leak = given & sealed
    if leak:
        raise ValueError(f"test tasks are sealed and cannot be collected: {sorted(leak)}")
    if not allow_dev and (given & dev):
        raise ValueError(f"development tasks require allow_dev=True: {sorted(given & dev)}")


def target_state_hint(composite_task, state):
    """Names of unsatisfied milestone conditions for a task state, or empty list."""
    rules = progress.rules_for(composite_task)
    snap = progress.snapshot(state) if hasattr(state, "objects") else state
    missing = []
    for name, (_, holds) in rules.items():
        try:
            if not holds(snap):
                missing.append(name)
        except (KeyError, TypeError):
            continue
    return missing


def hint_text(reason, level, composite_task=None, state=None):
    """Collection-only feedback without prescribing a tool call."""
    if level == "precondition":
        return (f"Collection hint (precondition): {reason} "
                "Adjust your plan without repeating the invalid action.")
    missing = target_state_hint(composite_task, state) if (composite_task and state is not None) else []
    tail = (f" Still needed for the goal (target state): {', '.join(missing)}."
            if missing else " Re-check the task goal (target state) before choosing your next step.")
    return f"Collection hint (precondition): {reason}.{tail}"


def collect_turn(agent, ask, validate, *, max_retries=DEFAULT_MAX_RETRIES,
                 composite_task=None, state=None):
    """Run attempt 0 unassisted, then up to max_retries hint-guided retries."""
    attempts = []
    last_reply = None
    last_err = None
    hint_used = None
    for attempt in range(max_retries + 1):
        if attempt == 0:
            level, hint = None, None
        elif attempt == 1:
            level = "precondition"
            hint = hint_text(last_err, level, composite_task, state)
        else:
            level = "target_state"
            hint = hint_text(last_err, level, composite_task, state)
        reply = ask(attempt, hint)
        name, args = liveboard.tool_call(reply)
        err = validate(reply)
        attempts.append({
            "attempt": attempt,
            "agent": agent,
            "tool": name,
            "args": deepcopy(args) if isinstance(args, dict) else {},
            "error": err,
            "hint_level": level,
            "hint": hint,
        })
        last_reply, last_err = reply, err
        if err is None:
            hint_used = level if attempt > 0 else None
            return {
                "reply": reply,
                "resolved": True,
                "assisted": attempt > 0,
                "hint_used": hint_used,
                "attempts": attempts,
            }
    return {
        "reply": last_reply,
        "resolved": False,
        "assisted": False,
        "hint_used": None,
        "attempts": attempts,
    }


def _step_attempts_info(attempts):
    """Return (failed_attempts, highest_hint_level) for one resolved step."""
    failed = [a for a in attempts if a.get("error")]
    if not failed:
        return [], None
    level = None
    for a in attempts:
        lvl = a.get("hint_level")
        if _HINT_RANK.get(lvl, 0) > _HINT_RANK.get(level, 0):
            level = lvl
    return failed, level


def build_views(trace, attempt_log, reads=None, *, allow_recovery=True, rejected=False):
    """Attach clean prevention and optional ordinary-error recovery views to one record."""
    rec = extract.record(trace, reads=reads, rejected=rejected)
    for unit in rec["units"]:
        prevention = {a: extract.example(rec, unit, a) for a in sorted(unit["targets"])}
        view_data = {"prevention": prevention}
        assisted = False
        hint_used = None
        recovery = {}
        for agent, indices in sorted(unit["targets"].items()):
            errors_by_step = {}
            for idx in indices:
                failed, level = _step_attempts_info(attempt_log.get(idx, []))
                if failed:
                    assisted = True
                    if _HINT_RANK.get(level, 0) > _HINT_RANK.get(hint_used, 0):
                        hint_used = level
                    errors_by_step[idx] = failed
            if allow_recovery and errors_by_step:
                entries = []
                for entry in prevention[agent]:
                    if entry["role"] == "own" and entry["index"] in errors_by_step:
                        for fail in errors_by_step[entry["index"]]:
                            # Never copy hint or hint_level into training views.
                            entries.append({
                                "role": "own_error",
                                "index": entry["index"],
                                "tick": entry["tick"],
                                "tool": fail.get("tool"),
                                "args": deepcopy(fail.get("args") or {}),
                                "error": str(fail["error"]),
                                "mask": 0,
                            })
                    entries.append(entry)
                recovery[agent] = entries
        views = ["prevention"]
        if recovery:
            view_data["recovery"] = recovery
            views.append("recovery")
        unit["views"] = views
        unit["assisted"] = assisted
        unit["hint_used"] = hint_used
        unit["view_data"] = view_data
    return rec


def _location_open(spec, state, location):
    """Whether every part that must be open to pick up at `location` is open."""
    for rule in spec.task_preconditions:
        if (rule.get("kind") == "fixture_part_state_required_for_pickup"
                and rule.get("source_id") == location):
            part = state["fixtures"][rule["fixture_id"]]["parts"][rule["part_id"]]
            if part["state"] != rule["required_state"]:
                return False
    return True


# D009 T031 W032
def reached_milestones(trace, trail):
    """Milestones whose prerequisite held at some point in the episode.

    An object can be retrieved once its container is open, and can be placed
    once a robot has held it. Everything else was never an opportunity, and
    neither is a milestone the start state already meets (D020).
    """
    from robotalk.tasks.specs import load_task_spec
    spec = load_task_spec(trace["composite_task"])
    states = [trace["initial_state"], *(c["after"] for c in trail["commits"])]
    rules = progress.rules_for(trace["composite_task"])
    out = set()
    for name, (_, holds) in rules.items():
        if any(holds(s) for s in states):
            out.add(name)
            continue
        if name.endswith("_retrieved"):
            obj = name[:-len("_retrieved")]
            objects = states[0]["objects"]
            ids = [obj] if obj in objects else [o for o in objects if o.startswith(obj)]
            if any(_location_open(spec, s, s["objects"][o]["location"]) for s in states for o in ids):
                out.add(name)
            continue
        needs = [r for r in rules if r.endswith("_retrieved")
                 and name.startswith(r[:-len("retrieved")])]
        if not needs or any(rules[r][1](s) for r in needs for s in states):
            out.add(name)
    return out - progress.done_at_start(trace)


def first_attempt_mastery(episodes, previous=None):
    """Estimate mastery strictly from pre-retry (attempt 0) outcomes."""
    raw = [{m: info["first_attempt"] for m, info in ep.items()} for ep in episodes]
    return sampler.mastery(raw, previous=previous)


# D013 T037 W038
def server_failed(record):
    """Whether the model server failed during an attempt. RoboTalk logs that as a refused call."""
    return any(str(s.get("reason") or "").startswith("RuntimeError: vLLM") for s in record.get("steps", []))


def summary_stats(records):
    """Summarize usable unit yield, separating first-attempt vs assisted and views."""
    by_kind, by_view, by_hint = Counter(), Counter(), Counter()
    complete_clean = first_attempt_units = assisted_units = 0
    for rec in records:
        if rec["outcome"]["complete"]:
            complete_clean += 1
        for unit in rec["units"]:
            by_kind[unit["kind"]] += 1
            if unit.get("assisted"):
                assisted_units += 1
                by_hint[unit.get("hint_used") or "none"] += 1
            else:
                first_attempt_units += 1
            for view in unit.get("views", []):
                by_view[view] += 1
    return {
        "episodes": len(records),
        "complete_clean": complete_clean,
        "first_attempt_units": first_attempt_units,
        "assisted_units": assisted_units,
        "by_kind": dict(sorted(by_kind.items())),
        "by_view": dict(sorted(by_view.items())),
        "by_hint": dict(sorted(by_hint.items())),
    }


def invited_opener(episode, start_index=0, agents=("agent_0", "agent_1")):
    """Counterbalance which robot is invited to announce first across episodes (D019)."""
    return agents[(episode + start_index) % len(agents)]


# D019 T031 W032
def scene_opener(base_seed, task, trajectory_id, attempt):
    """Invited robot for the given attempt (0, 1, ...) on one scene.

    The seed picks who starts the pair. The second attempt swaps the robots.
    """
    digest = hashlib.sha256(f"{base_seed}|{task}|{trajectory_id}|opener".encode("utf8")).digest()
    return invited_opener(attempt, start_index=digest[0] & 1)


def paired_episodes(select, tasks):
    """Wrap RoboTalk's episode selection so each scene runs twice in a row (D019).

    The number of episodes stays the same: half the scenes, two attempts each.
    """
    def wrapped(*args, **kwargs):
        out = {}
        for task, rows in select(*args, **kwargs).items():
            if task in tasks and len(rows) % 2:
                raise ValueError(f"paired openings need an even episode count, {task} has {len(rows)}")
            out[task] = [dict(row) for row in rows[:len(rows) // 2] for _ in range(2)]
        return out
    return wrapped


# D020 T032 W033
def repeated_episodes(select, attempts):
    """Wrap RoboTalk's episode selection so each scene is played `attempts` times in a row."""
    def wrapped(*args, **kwargs):
        return {task: [dict(row) for row in rows for _ in range(attempts)]
                for task, rows in select(*args, **kwargs).items()}
    return wrapped


# D006 D008 D019 T031 W032
def attempt_request(feature, board_text, offer_read, attempt=0, cue=None, hint=None,
                    facts=None):
    """The prompt for one attempt. Without cue and hint, attempt 0 is the stored training prompt."""
    req = claim.adapt(feature, board_text, offer_read and attempt == 0, facts)
    user = next(m for m in reversed(req["messages"]) if m["role"] == "user")
    for text in (cue, hint):
        if text:
            look_once._add_text(user, text)
    return req


def opening_cue(agent, tick, invited):
    """One-turn collection-only invitation; never assigns a subtask or scripts a message (D019)."""
    if tick != 0 or agent != invited:
        return None
    return ("Opening turn: if you wish, you may post first on the public board to share "
            "which part you plan to do. You are still free to act or stay silent, and you "
            "do not need to wait for a reply.")


def capture_record(*, episode, task, trajectory_id, tick, step_index, agent,
                   invited_opener, clean_req, reply, resolved, assisted, hint_used,
                   attempts):
    """Store one clean model turn (no D019 cue, no STaR hint) for SFT training (D008 D019 T029)."""
    return {
        "episode": episode,
        "task": task,
        "trajectory_id": trajectory_id,
        "tick": tick,
        "step_index": step_index,
        "agent": agent,
        "invited_opener": invited_opener,
        "messages": deepcopy(clean_req.get("messages", [])),
        "image_paths": list(clean_req.get("image_paths", [])),
        "tool_schemas": deepcopy(clean_req.get("tool_schemas", [])),
        "reply": str(reply) if reply is not None else "",
        "plan": turn_form.plan_of(reply),  # D024 T035 W036
        "resolved": bool(resolved),
        "assisted": bool(assisted),
        "hint_used": hint_used,
        "attempts": [
            {k: deepcopy(a[k]) for k in ("attempt", "agent", "tool", "args", "error") if k in a}
            for a in attempts
        ],
    }


def build_sft_examples(unit, turns_by_step, view="prevention"):
    """Build masked SFT examples for one verified unit and selected view (D008 D009 T029)."""
    if view not in unit.get("view_data", {}):
        return []
    out = []
    for agent, entries in sorted(unit["view_data"][view].items()):
        seen_errors = {}
        for entry in entries:
            if entry["role"] == "own_error":
                seen_errors.setdefault(entry["index"], []).append(entry)
                continue
            if entry.get("mask") != 1:
                continue
            turn = turns_by_step.get(entry["index"])
            if not turn:
                continue
            messages = deepcopy(turn["messages"])
            if messages and messages[-1].get("role") == "assistant":
                messages = messages[:-1]
            if view == "recovery" and entry["index"] in seen_errors:
                user = next((m for m in reversed(messages) if m.get("role") == "user"), None)
                if user is not None:
                    for err in seen_errors[entry["index"]]:
                        look_once._add_text(
                            user,
                            f"Previous rejected attempt: {err.get('tool')} "
                            f"args={json.dumps(err.get('args') or {}, sort_keys=True)} "
                            f"FAILED: {err['error']}",
                        )
            out.append({
                "unit_id": unit["id"],
                "view": view,
                "agent": agent,
                "step_index": entry["index"],
                "messages": messages,
                "image_paths": list(turn.get("image_paths", [])),
                "tool_schemas": deepcopy(turn.get("tool_schemas", [])),
                "target_text": str(turn["reply"]),
                "plan": turn.get("plan", ""),
            })
    return out


def _strip_cli(argv):
    """Extract star.py flags and return (opts, remaining_argv)."""
    max_retries = DEFAULT_MAX_RETRIES
    allow_recovery = True
    allow_dev = False
    d019_cue = False
    base_seed = DEFAULT_SEED
    attempts = 1
    resume_plan = None
    rest = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--max-retries":
            max_retries = int(argv[i + 1])
            i += 2
        elif arg.startswith("--max-retries="):
            max_retries = int(arg.split("=", 1)[1])
            i += 1
        elif arg == "--no-recovery":
            allow_recovery = False
            i += 1
        elif arg == "--allow-dev":
            allow_dev = True
            i += 1
        elif arg == "--d019-cue":
            d019_cue = True
            i += 1
        elif arg == "--resume-plan":
            resume_plan = argv[i + 1]
            i += 2
        elif arg.startswith("--resume-plan="):
            resume_plan = arg.split("=", 1)[1]
            i += 1
        elif arg == "--attempts":
            attempts = int(argv[i + 1])
            i += 2
        elif arg.startswith("--attempts="):
            attempts = int(arg.split("=", 1)[1])
            i += 1
        elif arg == "--base-seed":
            base_seed = int(argv[i + 1])
            i += 2
        elif arg.startswith("--base-seed="):
            base_seed = int(arg.split("=", 1)[1])
            i += 1
        else:
            rest.append(arg)
            i += 1
    if max_retries < 0 or max_retries > DEFAULT_MAX_RETRIES:
        raise ValueError(f"--max-retries must be between 0 and {DEFAULT_MAX_RETRIES}")
    if attempts < 1:
        raise ValueError("--attempts must be at least 1")
    if attempts > 1 and d019_cue:
        raise ValueError("--d019-cue already plays each scene twice, so leave out --attempts")
    if resume_plan and (attempts > 1 or d019_cue or max_retries):
        raise ValueError("--resume-plan sets the episodes and the hint, so use it with --max-retries 0 only")
    opts = {
        "attempts": attempts,
        "resume_plan": resume_plan,
        "max_retries": max_retries,
        "allow_recovery": allow_recovery,
        "allow_dev": allow_dev,
        "d019_cue": d019_cue,
        "base_seed": base_seed,
    }
    return opts, rest


def _extract_tasks(argv):
    tasks = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("--tasks", "--task") and i + 1 < len(argv):
            tasks += [t.strip() for t in argv[i + 1].split(",") if t.strip()]
            i += 2
        elif arg.startswith(("--tasks=", "--task=")):
            tasks += [t.strip() for t in arg.split("=", 1)[1].split(",") if t.strip()]
            i += 1
        else:
            i += 1
    return tasks


def collection_tasks(argv, allow_dev=False):
    """The named tasks of a run. Refuse a run that names none (D012 T031 W032)."""
    for arg in argv:
        flag = arg.split("=", 1)[0]
        if flag == "--resume":
            raise ValueError("star.py cannot resume: its logs must cover the whole run")
        if flag.startswith("--ta") and flag not in ("--tasks", "--task"):
            raise ValueError(f"write --tasks in full, not {flag}")
    tasks = _extract_tasks(argv)
    if not tasks:
        raise ValueError("--tasks is required, so a sealed task can never run by default")
    check_collection_tasks(tasks, allow_dev=allow_dev)
    return tasks


def main():
    from robotalk.evaluation import live_sim_eval as live
    from robotalk.tasks.shared import scheduling

    opts, raw_args = _strip_cli(sys.argv[1:])
    tasks = collection_tasks(raw_args, allow_dev=opts["allow_dev"])

    argv = [sys.argv[0], *claim.arguments(raw_args)]
    out_dir = next((a.split("=", 1)[1] for a in argv if a.startswith("--output-dir=")), None)
    if out_dir is None and "--output-dir" in argv:
        out_dir = argv[argv.index("--output-dir") + 1]
    if out_dir and (Path(out_dir) / "live_sim_trajectories.jsonl").exists():
        raise ValueError(f"{out_dir} already holds a run. Use a new folder.")
    img_dir = (Path(out_dir) / "captured_images") if out_dir else None
    if img_dir is not None:
        img_dir.mkdir(parents=True, exist_ok=True)

    resumer = None
    if opts["resume_plan"]:  # D023 T034 W035
        import resume
        items = json.loads(Path(opts["resume_plan"]).read_text(encoding="utf8"))
        resumer = resume.Resumer(items, tasks)
        if not out_dir:
            raise ValueError("--resume-plan needs --output-dir, so the tries stay marked as hinted")
        (Path(out_dir) / resume.PLAN).write_text(json.dumps(items, indent=1), encoding="utf8")

    board = liveboard.LiveBoard(defer_posts=True)
    generate = live.VllmPolicy.generate
    orig_mirror_init = live.FsmMirror.__init__
    state_box = {"mirror": None, "episode": -1, "episodes": [], "captured": [], "invited": {}, "scenes": Counter()}

    def mirror_init(self, *args, **kwargs):
        orig_mirror_init(self, *args, **kwargs)
        state_box["mirror"] = self
        state_box["episode"] += 1
        state_box["episodes"].append([])

    def invited_for(feature, ep):
        """Fix the invited robot once per episode, by scene and attempt (D019)."""
        with board.lock:
            if ep not in state_box["invited"]:
                scene = (str(feature.get("task_name") or ""), str(feature.get("trajectory_id") or ""))
                state_box["invited"][ep] = scene_opener(
                    opts["base_seed"], *scene, state_box["scenes"][scene])
                state_box["scenes"][scene] += 1
            return state_box["invited"][ep]

    def _copy_images(paths, ep, turn, actor):
        if img_dir is None or not paths:
            return list(paths or [])
        saved = []
        for idx, src in enumerate(paths):
            sp = Path(src)
            if not sp.exists():
                continue
            dst = img_dir / f"ep{ep:02d}_t{turn:03d}_{actor}_{idx}{sp.suffix or '.jpg'}"
            shutil.copy2(sp, dst)
            saved.append(str(dst))
        return saved

    def get_seed(self):
        return getattr(_TLS, "seed", self._sdmas_base_seed)

    def set_seed(self, value):
        self._sdmas_base_seed = value

    def validate_reply(agent, reply, has_images=False):
        name, args = liveboard.tool_call(reply)
        if not name:
            return "Response did not contain a valid <tool_call> block."
        if name == "read_messages":
            return "read_messages is not available on this turn."
        if name == "get_image":
            if has_images:
                return "get_image is not available when pictures are attached."
            return None
        mirror = state_box["mirror"]
        if mirror is None:
            return None
        if name == "communicate":
            if liveboard._valid_post(args) is None:
                return "communicate requires a non-empty message and no unknown args."
            reply_to_check = claim.broadcast(reply, agent)
            _, b_args = liveboard.tool_call(reply_to_check)
            step = {"agent": agent, "tool": "communicate", "args": b_args or {}}
            errs = mirror.validate_cycle_preconditions([step])
            return errs.get(agent)
        if name == "wait_for_signal":
            return mirror.validate_wait_call({"agent": agent, "tool": name, "args": args or {}})
        errs = mirror.validate_cycle_preconditions([{"agent": agent, "tool": name, "args": args or {}}])
        return errs.get(agent)

    def with_star(self, feature):
        actor = feature.get("agent_id")
        turn = feature.get("step_index", 0)
        ep = max(state_box["episode"], 0)
        mirror = state_box["mirror"]
        composite = mirror.validator.composite_task if mirror is not None else None
        cur_state = mirror.runtime_state if mirror is not None else None
        facts = claim.fact_lines(cur_state, actor)  # D022 D027 T035 W036

        stored = resumer.next_replay(ep, actor, str(feature.get("trajectory_id") or "")) if resumer else None
        help_text = resumer.hint(ep, actor, composite, cur_state) if resumer and not stored else None

        def _call_with_seed(req, seed_retry):
            _TLS.seed = request_seed(opts["base_seed"], ep, turn, actor, seed_retry)
            try:
                return generate(self, req)
            finally:
                _TLS.__dict__.pop("seed", None)

        def _record_turn(res, invited, clean_req, copied_imgs):
            with board.lock:
                if state_box["episodes"]:
                    state_box["episodes"][-1].append({
                        "tick": board.tick,
                        "board_episode": len(board.episodes) - 1,
                        "step_index": turn,
                        "agent": actor,
                        "invited_opener": invited,
                        "resolved": res["resolved"],
                        "assisted": res["assisted"],
                        "hint_used": res["hint_used"],
                        "attempts": res["attempts"],
                    })
                req_copy = deepcopy(clean_req)
                req_copy["image_paths"] = copied_imgs
                state_box["captured"].append(capture_record(
                    episode=ep,
                    task=str(feature.get("task_name") or ""),
                    trajectory_id=str(feature.get("trajectory_id") or ""),
                    tick=board.tick,
                    step_index=turn,
                    agent=actor,
                    invited_opener=invited,
                    clean_req=req_copy,
                    reply=res["reply"],
                    resolved=res["resolved"],
                    assisted=res["assisted"],
                    hint_used=res["hint_used"],
                    attempts=res["attempts"],
                ))

        def replay_board(board_text, offer_read):
            """D023 T034 W035: give back a stored reply, and store its prompt as it is now."""
            if offer_read and stored["read"]:
                return '<tool_call>\n{"name": "read_messages", "arguments": {}}\n</tool_call>'
            clean_req = attempt_request(feature, board_text, False, facts=facts)
            res = collect_turn(actor, lambda attempt, hint: live._GeneratedPolicyText(
                stored["reply"], reasoning_text=stored.get("plan", "")),
                               lambda r: validate_reply(actor, r, has_images=bool(feature.get("image_paths"))),
                               max_retries=0)
            _record_turn(res, None, clean_req, _copy_images(clean_req.get("image_paths", []), ep, turn, actor))
            return res["reply"]

        def ask_board(board_text, offer_read):
            invited = invited_for(feature, ep) if opts["d019_cue"] else None
            cue = opening_cue(actor, board.tick, invited) if opts["d019_cue"] else help_text
            first_reply = None
            if offer_read:
                first_reply = _call_with_seed(
                    attempt_request(feature, board_text, True, cue=cue, facts=facts), -1)
                if liveboard.tool_call(first_reply)[0] == "read_messages":
                    return first_reply

            clean_req = attempt_request(feature, board_text, offer_read, facts=facts)
            copied_imgs = _copy_images(clean_req.get("image_paths", []), ep, turn, actor)

            def ask_retry(attempt, hint):
                if attempt == 0 and first_reply is not None:
                    return first_reply
                req = attempt_request(feature, board_text, offer_read, attempt, cue, hint, facts)
                return _call_with_seed(req, attempt)

            res = collect_turn(
                actor,
                ask_retry,
                lambda r: validate_reply(actor, r, has_images=bool(feature.get("image_paths"))),
                max_retries=opts["max_retries"],
                composite_task=composite,
                state=cur_state,
            )
            if help_text:
                res.update(assisted=True, hint_used=f"resume_level_{resumer.items[ep]['level']}")
            _record_turn(res, invited, clean_req, copied_imgs)
            return res["reply"]

        reply = board.turn(actor, replay_board if stored else ask_board)
        return claim.broadcast(reply, actor)

    select = live._manifest_episodes
    if resumer:
        select = resumer.select(select)
    elif opts["d019_cue"]:
        select = paired_episodes(select, set(tasks))
    elif opts["attempts"] > 1:
        select = repeated_episodes(select, opts["attempts"])

    with patch.object(live, "_manifest_episodes", select), \
            patch.object(live.VllmPolicy, "seed", property(get_seed, set_seed), create=True), \
            patch.object(live.VllmPolicy, "generate", with_star), \
            patch.object(live.VllmPolicy, "replay_call_count", property(
                lambda self: resumer.replayed(state_box["episode"]) if resumer else 0), create=True), \
            patch.object(live.FsmMirror, "__init__", mirror_init), \
            patch.object(live, "urllib_request", turn_form.forced(live.urllib_request)), \
            patch.object(scheduling, "ConcurrentScheduler", liveboard.ticking(scheduling.ConcurrentScheduler, board)), \
            patch.object(live.AgentRuntime, "deliver", liveboard.private_deliver(live.AgentRuntime.deliver, board)), \
            patch.object(sys, "argv", argv):
        try:
            live.main()
        finally:
            if out_dir:
                Path(out_dir).mkdir(parents=True, exist_ok=True)
                (Path(out_dir) / "board_log.json").write_text(json.dumps(board.episodes, indent=1), encoding="utf8")
                (Path(out_dir) / "star_log.json").write_text(json.dumps(state_box["episodes"], indent=1), encoding="utf8")
                (Path(out_dir) / "sft_turns.jsonl").write_text(
                    "".join(json.dumps(r) + "\n" for r in state_box["captured"]), encoding="utf8"
                )
    played = Path(out_dir) / "live_sim_trajectories.jsonl" if out_dir else None
    if played and played.exists():
        failed = sum(server_failed(json.loads(l)) for l in played.read_text(encoding="utf8").splitlines() if l)
        if failed:
            raise SystemExit(f"the model server failed in {failed} attempts of {out_dir}. Play this run again.")


if __name__ == "__main__":
    main()
