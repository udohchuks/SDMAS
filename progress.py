"""Progress verification from committed simulator changes (D007).

The verifier may read simulator state the agents cannot see. It never
reads messages as evidence: a handoff is credited only when removing the
enabling action makes the partner's later action fail.
"""
# D007 T003 W003
from copy import deepcopy
from functools import lru_cache

from native import fixture  # noqa: F401  (puts the pinned RoboTalk on sys.path)

PHYSICAL_EXCLUDED = None  # filled lazily from RoboTalk's own tool sets

# D007 D012 T014 W016
def _placements(**destinations):
    """Only goal objects count. Capture each ID separately for multi-object tasks."""
    rules = {}
    for obj, destination in destinations.items():
        def held(state, obj=obj):
            return any(a["held_object"] == obj for a in state["agents"].values())

        def placed(state, obj=obj, destination=destination):
            return state["objects"][obj]["location"] == destination

        rules[f"{obj}_retrieved"] = ("historical", held)
        rules[f"{obj}_at_{destination}"] = ("persistent", placed)
    return rules


# Milestones per composite task. "historical" is credited once, the first
# time it holds. "persistent" is judged by the final state.
MILESTONES = {
    "LemonSeasoningFish": _placements(lemon="cutting_board"),
    "AddSugarCubes": _placements(sugar_cube_1="cake_plate", sugar_cube_2="cake_plate"),
    "AlcoholServingPrep": _placements(alcohol="dining_table", cup="dining_table"),
    "VeggieDipPrep": _placements(cucumber="tray", carrot="tray", bowl="tray"),
    "ServeSteak": _placements(steak="plate", pan="dining_table"),
    "PrepareCoffee": {
        **_placements(mug="coffee_machine"),
        "coffee_machine_on": ("persistent",
                              lambda s: s["machine_state"]["coffee_machine"]["turned_on"]),
    },
    "AddLemonToFish": {
        "lemon_retrieved": ("historical",
                            lambda s: any(a["held_object"] == "lemon_wedge"
                                          for a in s["agents"].values())),
        "lemon_on_fish": ("persistent",
                          lambda s: s["objects"]["lemon_wedge"]["location"] == "fish_plate"),
    },
}


# D007 D030 T038 W039
def _flag(state, path):
    value = state["machine_state"]
    for key in path:
        value = (value or {}).get(key)
    return bool(value)


def _goal_rules(conditions):
    """Milestones read from a verified spec's own goal conditions."""
    rules = {}
    for c in conditions:
        kind = c["kind"]
        if kind == "object_at_location":
            rules.update(_placements(**{c["object_id"]: c["location"]}))
        elif kind == "machine_flag_true":
            rules["_".join(c["machine_path"])] = ("persistent", lambda s, p=c["machine_path"]: _flag(s, p))
        elif kind == "fixture_part_state":
            rules[f"{c['fixture_id']}_{c['part_id']}_{c['state']}"] = ("persistent", lambda s, c=c: (
                s["fixtures"][c["fixture_id"]]["parts"][c["part_id"]]["state"] == c["state"]))
        elif kind == "object_at_location_one_of":
            obj, places = c["object_id"], c["locations"]
            rules[f"{obj}_retrieved"] = _placements(**{obj: None})[f"{obj}_retrieved"]
            rules[f"{obj}_at_{'_or_'.join(places)}"] = ("persistent", lambda s, o=obj, p=places: (
                s["objects"][o]["location"] in p))
        elif kind == "object_count_at_location":
            # The same objects may count for several places, so the count belongs to the place.
            for obj in c["object_ids"]:
                rules[f"{obj}_retrieved"] = _placements(**{obj: None})[f"{obj}_retrieved"]
            rules[f"{c['count']}_of_{'_'.join(c['object_ids'])}_at_{c['location']}"] = (
                "persistent", lambda s, c=c: sum(s["objects"][o]["location"] == c["location"]
                                                 for o in c["object_ids"]) >= c["count"])
        else:
            raise ValueError(f"no milestone rule for goal condition {kind}")
    return rules


@lru_cache(maxsize=None)
def rules_for(composite_task):
    """The milestones of one task: the table above, else its spec's goal."""
    if composite_task in MILESTONES:
        return MILESTONES[composite_task]
    from robotalk.tasks.specs import load_task_spec
    return _goal_rules(load_task_spec(composite_task).goal_conditions)


def _excluded():
    global PHYSICAL_EXCLUDED
    if PHYSICAL_EXCLUDED is None:
        from robotalk.tasks.shared.constants import OBSERVATION_TOOL_NAMES, SOCIAL_TOOL_NAMES
        PHYSICAL_EXCLUDED = frozenset(OBSERVATION_TOOL_NAMES) | frozenset(SOCIAL_TOOL_NAMES)
    return PHYSICAL_EXCLUDED


def snapshot(state):
    """The parts of the runtime state that physical actions change."""
    return {
        "objects": deepcopy(state.objects),
        "fixtures": deepcopy(state.fixtures),
        "machine_state": deepcopy(state.machine_state),
        "agents": {a: {"location": s.location, "held_object": s.held_object}
                   for a, s in state.agents.items()},
    }


def diff(before, after, path=""):
    """Paths whose values differ between two snapshots, as (path, old, new)."""
    if isinstance(before, dict) and isinstance(after, dict):
        out = []
        for key in sorted(set(before) | set(after), key=str):
            out += diff(before.get(key), after.get(key), f"{path}/{key}")
        return out
    return [] if before == after else [(path, before, after)]


def _validator(trace):
    from robotalk.tasks.shared.concurrent_fsm import ConcurrentTaskValidator
    from robotalk.tools.subatomic_tool_specs import build_model_tool_specs, canonicalize_model_tool_args
    from robotalk.tasks.shared.types import TaskInstance
    from robotalk.tasks.specs import load_task_spec
    from robotalk.tasks.specs.runtime import SpecDrivenTaskValidator

    class Recorder(ConcurrentTaskValidator):
        """Upstream validator that also records each committed change."""

        def replay(self, trace, *args, **kwargs):
            # Older traces name every destination target_id.
            steps = [{**s, "args": canonicalize_model_tool_args(s["tool"], s.get("args") or {})}
                     for s in trace["steps"]]
            return super().replay({**trace, "steps": steps}, *args, **kwargs)

        def _commit(self, step, state):
            before = snapshot(state)
            super()._commit(step, state)
            self.commits.append((step["step"], before, snapshot(state)))

    task = load_task_spec(trace["composite_task"])
    # D007 T032 W033: live play gives every task the shared tool list, so the
    # replay must too. The task's own list rejects calls that did run.
    spec = SpecDrivenTaskValidator(task, TaskInstance(initial_state=trace["initial_state"]),
                                   allowed_tool_specs_override=build_model_tool_specs(include_get_image=True))
    # D005 T023 W024: leaderless runs need no opening exchange.
    recorder = Recorder(spec, require_initial_communication=False)
    recorder.commits = []
    return recorder


def trail(trace):
    """Replay once. Return every committed call with its state change."""
    v = _validator(trace)
    run = v.replay(trace)
    return recorded_trail(trace, v, run)


# D007 D008 T015 W017
def recorded_trail(trace, v, run):
    """Index a completed recorder and its matching replay result."""
    numbers = [s["step"] for s in trace["steps"]]
    if len(set(numbers)) != len(numbers):
        raise ValueError("step numbers must be unique")
    where = {n: i for i, n in enumerate(numbers)}
    ticks = {e.index: e.tick for e in run.events}
    commits = []
    for number, before, after in v.commits:
        i = where[number]
        step = trace["steps"][i]
        commits.append({"index": i, "agent": step["agent"], "tool": step["tool"],
                        "tick": ticks.get(i), "changes": diff(before, after),
                        "before": before, "after": after})
    failed = where[run.step_error.step] if run.step_error is not None else None
    return {"commits": commits, "failed": failed, "goal_at": run.goal_at,
            "conflicts": list(run.conflicts), "final": snapshot(run.runtime_state)}


def handoffs(trace, base=None):
    """Enabling actions by one robot that a partner's later action needed.

    A link (k, j) is credited when k and j were both committed by different
    agents, k changed the state, and replacing k with an observation makes
    the replay fail exactly at j. A condition that was undone and restored
    credits the restoration, because removing the first action no longer
    breaks j.
    """
    base = trail(trace) if base is None else base
    physical = [c for c in base["commits"] if c["tool"] not in _excluded()]
    partner = {c["index"]: c for c in physical}
    links = []
    for k in physical:
        if not k["changes"]:
            continue
        probe = deepcopy(trace)
        probe["steps"][k["index"]].update(tool="get_image", args={"views": ["top_view"]})
        # D007 T023 W024: k's own later steps may fail first. Skip them and
        # replay again until a partner step fails or the replay is clean.
        while True:
            failed = trail(probe)["failed"]
            if failed is None:
                break
            if probe["steps"][failed]["agent"] != k["agent"]:
                j = partner.get(failed)
                if j is not None:
                    links.append({"enabler": k["index"], "outcome": j["index"],
                                  "by": k["agent"], "for": j["agent"],
                                  "changes": k["changes"]})
                break
            probe["steps"][failed].update(tool="get_image", args={"views": ["top_view"]})
    return links


# D007 D020 T032 W033
def done_at_start(trace):
    """Milestones the start state already meets. Doing them again earns nothing."""
    rules, state = rules_for(trace["composite_task"]), trace["initial_state"]
    out = set()
    for name, (_, holds) in rules.items():
        try:
            if holds(state):
                out.add(name)
        except (KeyError, TypeError):
            continue
    # An object that is already in place was retrieved before the start.
    for name in rules:
        if name.endswith("_retrieved") and any(d.startswith(name[:-len("retrieved")]) for d in out):
            out.add(name)
    return out


def milestones(trace, run=None):
    """Milestone credit for one trace under its task's rules.

    Pass a precomputed trail as run to judge an edited final state.
    """
    run = trail(trace) if run is None else run
    rules = rules_for(trace["composite_task"])
    # D007 T023 W024: only a physical call that makes a condition true earns it.
    physical = [c for c in run["commits"] if c["tool"] not in _excluded()]
    out = {}
    before_start = done_at_start(trace)
    for name, (kind, holds) in rules.items():
        hits = [c["index"] for c in run["commits"] if holds(c["after"])]
        first = hits[0] if hits else None
        held = (first is not None) if kind == "historical" else holds(run["final"])
        made = [c["index"] for c in physical if holds(c["after"]) and not holds(c["before"])]
        credit = made[0] if made else None
        if kind == "persistent":
            # Only the call that started the surviving streak earns credit.
            credit = None
            if held:
                for commit in reversed(physical):
                    if not holds(commit["after"]):
                        break
                    if not holds(commit["before"]):
                        credit = commit["index"]
                        break
        if name in before_start:
            credit = None
        out[name] = {"kind": kind, "first_at": first, "held_at": hits,
                     "credited_at": [credit] if credit is not None else [],
                     "held_at_end": held}
    return out
