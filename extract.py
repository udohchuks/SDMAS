"""One joint record per episode, with per-agent loss masks (D008).

The record stores the steps once. Each verified unit is an index into them:
a tick range and, per robot, the step indices it is trained to produce.
A robot's local view holds its own executed steps and the partner's
messages from the tick after they were sent. It never holds the partner's
actions or images, a rejected call, or anything after the failure.
"""
# D008 T005 W005
from copy import deepcopy
import hashlib
import json

from progress import _validator, handoffs, milestones, recorded_trail


def _key(trace):
    body = [trace["composite_task"], trace["initial_state"],
            [[s["agent"], s["tool"], s["args"]] for s in trace["steps"]]]
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf8")).hexdigest()[:16]


def _replay(trace):
    return _validator(trace).replay(trace)


def _clean_prefix(trace, ticks, end):
    """The executed steps up to tick `end` must replay with no rejected call."""
    probe = deepcopy(trace)
    probe["steps"] = [s for i, s in enumerate(trace["steps"])
                      if ticks[i] is not None and ticks[i] <= end]
    return bool(probe["steps"]) and _replay(probe).step_error is None


def record(trace):
    """Replay one episode and index its verified units."""
    trace = deepcopy(trace)
    recorder = _validator(trace)  # D007 D008 T015 W017
    run = recorder.replay(trace)
    ticks = [None] * len(trace["steps"])
    for e in run.events:
        ticks[e.index] = e.tick
    failed = None
    if run.step_error is not None:
        failed = next(i for i, s in enumerate(trace["steps"]) if s["step"] == run.step_error.step)
    complete = (failed is None and run.goal_at is not None and not run.conflicts
                and not run.protocol and not run.blocked)
    agents = sorted({s["agent"] for s in trace["steps"]})
    units = []
    if complete:
        units.append({"kind": "complete", "milestone": None,
                      "ticks": [0, max(t for t in ticks if t is not None)],
                      "targets": {a: [i for i, s in enumerate(trace["steps"])
                                      if s["agent"] == a and ticks[i] is not None]
                                  for a in agents}})
    else:
        taken = set()
        candidates = []
        base = recorded_trail(trace, recorder, run)
        for link in handoffs(trace, base):
            k, j = link["enabler"], link["outcome"]
            candidates.append(("handoff", None, [ticks[k], ticks[j]],
                               {link["by"]: [k], link["for"]: [j]}))
        for name, m in milestones(trace, base).items():
            if m["credited_at"]:  # D007 D008 T014 W016
                i = m["credited_at"][0]
                candidates.append(("milestone", name, [ticks[i], ticks[i]],
                                   {trace["steps"][i]["agent"]: [i]}))
        for kind, name, span, targets in candidates:
            targets = {a: [i for i in idx if i not in taken] for a, idx in targets.items()}
            targets = {a: idx for a, idx in targets.items() if idx}
            if not targets or not _clean_prefix(trace, ticks, span[1]):
                continue
            taken.update(i for idx in targets.values() for i in idx)
            units.append({"kind": kind, "milestone": name, "ticks": span, "targets": targets})
    return {"episode": _key(trace), "task": trace["composite_task"],
            "initial_state": trace["initial_state"], "steps": trace["steps"], "ticks": ticks,
            "outcome": {"complete": complete, "failed": failed, "goal_at": run.goal_at},
            "units": units}


def local_view(rec, agent):
    """What one robot authored and was told, in tick order."""
    view = []
    for i, s in enumerate(rec["steps"]):
        t = rec["ticks"][i]
        if t is None:
            continue
        if s["agent"] == agent:
            view.append({"role": "own", "index": i, "tick": t,
                         "tool": s["tool"], "args": s["args"]})
        elif s["tool"] == "communicate" and s["args"].get("to") in (agent, None, "all"):
            view.append({"role": "incoming", "index": i, "sent": t, "tick": t + 1,
                         "from": s["agent"], "text": s["args"].get("message", "")})
    view.sort(key=lambda e: (e["tick"], e["role"] != "incoming", e["index"]))
    return view


def example(rec, unit, agent):
    """The robot's view up to the unit's last tick, with its loss mask."""
    targets = set(unit["targets"].get(agent, []))
    return [dict(e, mask=int(e["role"] == "own" and e["index"] in targets))
            for e in local_view(rec, agent) if e["tick"] <= unit["ticks"][1]]


def dedupe(records):
    """Keep the first record of each identical scene and action sequence."""
    seen, out = set(), []
    for r in records:
        if r["episode"] not in seen:
            seen.add(r["episode"])
            out.append(r)
    return out
