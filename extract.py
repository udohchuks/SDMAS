"""One joint record per episode, with per-agent loss masks (D008).

The record stores the steps once. Each verified unit is an index into them:
a tick range and, per robot, the step indices it is trained to produce.
A robot's local view holds its own executed steps and the board posts it
chose to read (D006), at the step it read them. It never holds the
partner's actions or images, an unread post, a rejected call, or anything
after the failure.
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


def _waits_forever(run):
    """Conflict lines that say an agent waits for a release that never comes."""
    return [c.split(" -- ")[0] for c in run.conflicts if " is blocked forever from " in c]


def _clean_prefix(trace, ticks, end, full=None):
    """The executed steps up to tick `end` must replay with no rejected call,
    resource conflict or protocol error (D008 T023 W024).

    Cutting the episode can leave a partner in a wait that the full run `full`
    later releases. That is caused by the cut, so it does not count (T031)."""
    probe = deepcopy(trace)
    probe["steps"] = [s for i, s in enumerate(trace["steps"])
                      if ticks[i] is not None and ticks[i] <= end]
    if not probe["steps"]:
        return False
    run = _replay(probe)
    if run.step_error is not None or run.protocol:
        return False
    if not run.conflicts and not run.blocked:
        return True
    # D008 T031 W032
    waits = _waits_forever(run)
    if len(waits) != len(run.conflicts) or len(waits) != len(run.blocked):
        return False
    full = _replay(trace) if full is None else full
    return full.step_error is None and not set(waits) & set(_waits_forever(full))


# D006 D008 T023 T027
def board_reads(trace, events, agents=("agent_0", "agent_1")):
    """Map one episode's board log onto its steps.

    Each post or act event is one turn, so the k-th such event of a robot is
    its k-th step. When posts carry a tick, sequence IDs follow Board.commit()'s
    (tick, agent_index) order rather than event arrival order. A read lists the
    seqs it returned and comes before the reader's next step.
    """
    turns = {}
    for i, s in enumerate(trace["steps"]):
        turns.setdefault(s["agent"], []).append(i)
    used = {a: 0 for a in turns}
    post_entries, reads = [], {}
    pending = {}
    for e in events:
        agent = e["agent"]
        if e["event"] == "read":
            pending.setdefault(agent, []).extend(e["seqs"])
            continue
        if used.get(agent, 0) >= len(turns.get(agent, [])):
            raise ValueError(f"board log has more turns for {agent} than the trace")
        i = turns[agent][used[agent]]
        used[agent] += 1
        if e["event"] == "post":
            if trace["steps"][i]["tool"] != "communicate":
                raise ValueError(f"post at step {i} is not a communicate call")
            post_entries.append((i, e))
        if pending.get(agent):
            reads.setdefault(agent, []).append({"before": i, "posts": pending.pop(agent)})
    if post_entries and all("tick" in e for _, e in post_entries):
        order = list(agents) + sorted({e["agent"] for _, e in post_entries} - set(agents))
        post_entries.sort(key=lambda pair: (pair[1]["tick"], order.index(pair[1]["agent"])))
    posts = [i for i, _ in post_entries]
    for agent, entries in reads.items():
        for r in entries:
            r["posts"] = [posts[n] for n in r["posts"]]
    return reads


def record(trace, reads=None, rejected=False):
    """Replay one episode and index its verified units.

    rejected says the live run also had calls that never executed. Its finish
    is then not a full example, only its verified segments are (D020).

    reads comes from board_reads. Without it no robot saw a teammate post.
    """
    trace = deepcopy(trace)
    recorder = _validator(trace)  # D007 D008 T015 W017
    run = recorder.replay(trace)
    ticks = [None] * len(trace["steps"])
    for e in run.events:
        ticks[e.index] = e.tick
    failed = None
    if run.step_error is not None:
        failed = next(i for i, s in enumerate(trace["steps"]) if s["step"] == run.step_error.step)
    complete = (not rejected and failed is None and run.goal_at is not None and not run.conflicts
                and not run.protocol and not run.blocked)
    agents = sorted({s["agent"] for s in trace["steps"]})
    key = _key(trace)
    base = recorded_trail(trace, recorder, run)
    credited = {name: m["credited_at"][0]
                for name, m in milestones(trace, base).items() if m["credited_at"]}
    units = []
    if complete:
        units.append({"kind": "complete", "milestones": sorted(credited),
                      "ticks": [0, max(t for t in ticks if t is not None)],
                      "targets": {a: [i for i, s in enumerate(trace["steps"])
                                      if s["agent"] == a and ticks[i] is not None]
                                  for a in agents}})
    else:
        taken = {}
        candidates = []
        for link in handoffs(trace, base):
            k, j = link["enabler"], link["outcome"]
            candidates.append(("handoff", [], [ticks[k], ticks[j]],
                               {link["by"]: [k], link["for"]: [j]}))
        for name, i in credited.items():  # D007 D008 T014 W016
            candidates.append(("milestone", [name], [ticks[i], ticks[i]],
                               {trace["steps"][i]["agent"]: [i]}))
        for kind, names, span, targets in candidates:
            # D008 T023 W024: a milestone earned by a step that is already a
            # target joins that unit instead of being dropped.
            owner = next((taken[i] for idx in targets.values() for i in idx if i in taken), None)
            if owner is not None and names:
                owner["milestones"] = sorted(set(owner["milestones"]) | set(names))
            targets = {a: [i for i in idx if i not in taken] for a, idx in targets.items()}
            targets = {a: idx for a, idx in targets.items() if idx}
            if not targets or not _clean_prefix(trace, ticks, span[1], run):
                continue
            unit = {"kind": kind, "milestones": list(names), "ticks": span, "targets": targets}
            units.append(unit)
            taken.update((i, unit) for idx in targets.values() for i in idx)
        for unit in units:
            for name, i in credited.items():
                if any(i in idx for idx in unit["targets"].values()) and name not in unit["milestones"]:
                    unit["milestones"] = sorted(unit["milestones"] + [name])
    for n, unit in enumerate(units):  # D008 D009 T023 W024: the sampler's fields
        unit["id"] = f"{key}:{n}"
        unit["views"] = sorted(unit["targets"])
    return {"episode": key, "task": trace["composite_task"],
            "initial_state": trace["initial_state"], "steps": trace["steps"], "ticks": ticks,
            "reads": deepcopy(reads or {}),
            "outcome": {"complete": complete, "failed": failed, "goal_at": run.goal_at},
            "units": units}


def local_view(rec, agent):
    """What one robot authored and read, in tick order."""
    view = []
    ticks = rec["ticks"]
    for i, s in enumerate(rec["steps"]):
        if ticks[i] is not None and s["agent"] == agent:
            view.append({"role": "own", "index": i, "tick": ticks[i],
                         "tool": s["tool"], "args": s["args"]})
    # D006 T023 W024: posts are public and seen only when read.
    for r in rec.get("reads", {}).get(agent, []):
        later = [i for i in range(r["before"], len(ticks))
                 if ticks[i] is not None and rec["steps"][i]["agent"] == agent]
        if not later:
            continue
        tick = ticks[later[0]]
        for j in r["posts"]:
            s = rec["steps"][j]
            if ticks[j] is None or s["agent"] == agent or ticks[j] >= tick:
                continue
            view.append({"role": "incoming", "index": j, "sent": ticks[j], "tick": tick,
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
