"""Check the model's own plan line against the rules engine's state (D024).

A step with a wrong plan is not a training target. The check never writes or
corrects a plan.
"""
# D024 T036 W037
import re

import turn_form

NEUTRAL = {"get_image", "communicate", "wait_for_signal", "give_space", "read_messages"}
_TARGETS = ("support_id", "support_object_id", "receptacle_id", "reference_fixture_id", "reference_object_id", "target_id")


def _chain(state, name):
    """name, then the place it is on, and so on: cake_plate, dining_counter."""
    out = []
    while name and name not in out:
        out.append(name)
        name = (state["objects"].get(name) or {}).get("location")
    return out


def claimed(posts, objects):
    """Objects the partner said it will handle, in posts this robot has read."""
    words = {w for p in posts if p.strip().lower().startswith("i will") for w in re.findall(r"\w+", p)}
    return words & set(objects)


def why_wrong(plan, agent, tool, args, state, read_posts=()):
    """The first thing wrong with one plan, or None. state is what held before the call."""
    steps = turn_form.plan_steps(plan)
    if not steps:
        return "no plan"
    objects, held = state["objects"], state["agents"][agent]["held_object"]
    taken = claimed(read_posts, objects)
    for obj, place in steps:
        if obj not in objects or (place not in state["fixtures"] and place not in objects):
            return "unknown ID"
        if obj == place or objects[obj].get("location") == place:
            return "already there"
        if obj in taken and obj != held:
            return "claimed by the partner"
    obj, place = steps[0]
    if tool in NEUTRAL:
        return None
    if tool.startswith("place_"):
        fits = args.get("object_id") == obj and place in [args.get(t) for t in _TARGETS]
    elif tool == "pick_up_object":
        fits = args.get("object_id") == obj
    else:  # moving there, or opening and closing what is on the way
        near = _chain(state, place) if obj == held else _chain(state, objects[obj].get("location"))
        near += [state["fixtures"][n]["parent_fixture"] for n in near if (state["fixtures"].get(n) or {}).get("parent_fixture")]
        fits = (args.get("fixture_id") or args.get("target_id")) in near
    return None if fits else "does not fit the call"
