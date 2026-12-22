"""Turn a wrong placement into a correct example for the goal it reached (D029).

The state machine writes the new goal from what really happened. The example
never counts as a finish, for mastery or for the curriculum stages.
"""
# D029 T040 W041
from copy import deepcopy
import random
import re

import memorising
import progress
import turn_form

_TASK_TEXT = re.compile(r"(?m)^Task instruction: .*$")


def goal_text(obj, place, tool):
    word = "in" if tool.startswith("place_in") else "on"
    return f"Put the {obj.replace('_', ' ')} {word} the {place.replace('_', ' ')}."


def _with_goal(messages, text):
    """The stored prompt without its empty reply, with only the task text replaced."""
    out, changed = deepcopy(messages), 0
    if out and out[-1]["role"] == "assistant":
        out = out[:-1]
    for m in out:
        if m["role"] != "user" or not isinstance(m["content"], list):
            continue
        for part in m["content"]:
            if part.get("type") == "text":
                part["text"], n = _TASK_TEXT.subn(lambda _: f"Task instruction: {text}", part["text"])
                changed += n
    if changed != 1:
        raise ValueError(f"the prompt holds {changed} task texts, not 1")
    return out


def examples(task, sym, trail, turns, reads):
    """One example for each accepted placement that met no goal condition in a missed attempt."""
    if trail["goal_at"] is not None:
        return []
    rules = [holds for kind, holds in progress.rules_for(sym["composite_task"]).values() if kind == "persistent"]
    out = []
    for c in trail["commits"]:
        i, agent, step = c["index"], c["agent"], sym["steps"][c["index"]]
        obj = step["args"].get("object_id")
        if not c["tool"].startswith("place_") or i not in turns or obj not in c["after"]["objects"]:
            continue
        place = c["after"]["objects"][obj]["location"]
        if not place or c["before"]["objects"][obj]["location"] == place:
            continue
        if sym["initial_state"]["objects"][obj]["location"] == place:
            continue
        if any(holds(c["after"]) and not holds(c["before"]) for holds in rules):
            continue
        talked = any(s["agent"] == agent and s["tool"] == "communicate" for s in sym["steps"][:i])
        if talked or any(r["before"] <= i for r in reads.get(agent, [])):
            continue
        turn = turns[i]
        plan = turn_form.plan_steps(turn.get("plan", ""))
        if plan and tuple(plan[0]) != (obj, place):
            continue  # the plan would contradict the new goal
        out.append({"unit_id": f"hindsight:{i}", "task": task, "view": "hindsight", "agent": agent, "step_index": i,
                    "messages": _with_goal(turn["messages"], goal_text(obj, place, c["tool"])),
                    "image_paths": list(turn.get("image_paths", [])),
                    "tool_schemas": deepcopy(turn.get("tool_schemas", [])),
                    "target_text": str(turn["reply"]), "plan": turn.get("plan", "")})
    return out


def mix(own, extra, seed):
    """Add hindsight examples to a pass: never more than the others, and within the D025 limits."""
    extra = list(extra)
    random.Random(seed).shuffle(extra)
    for k in range(min(len(own), len(extra)), -1, -1):
        out = memorising.trim([*own, *extra[:k]])
        if 2 * sum(ex["view"] == "hindsight" for ex in out) <= len(out):
            return out
    return []
