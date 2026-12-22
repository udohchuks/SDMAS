"""Hint and resume (D023): turn a failed plain attempt into a second try from the failure point.

The rules engine finds the failure, picks the good calls to replay, and fills
in the hint. The model makes every new move itself, and the hint never enters
a training prompt.

    python resume.py plan RUN_DIR --dataset-root DIR --level 2 --out plan.json [--limit N]
    python star.py --resume-plan plan.json --tasks TASK --max-retries 0 ...
    python resume.py report RESUMED_DIR [RESUMED_DIR ...]
"""
# D020 D022 D023 T034 W035
import argparse
import json
from pathlib import Path
import re

import curriculum
import native
import progress
import train_sft

STALL = 8          # calls without a new milestone that count as a failure
TOP_LEVEL = 2      # 2: unmet conditions and the refusal reason, 1: unmet conditions, 0: plain
PLAN = "resume_plan.json"


# --- the hint: facts only, never a next move -------------------------------

def unmet(composite_task, state):
    """The goal conditions that do not hold yet, in symbolic IDs."""
    rules = progress.rules_for(composite_task)
    snap = progress.snapshot(state) if hasattr(state, "objects") else state
    out = []
    for name, (kind, holds) in rules.items():
        if kind != "persistent" or holds(snap):
            continue
        obj, at, place = name.partition("_at_")
        out.append(f"{obj} is not at {place}" if at else f"{name} is not true")
    return out


_REASONS = (
    (r"(\w+) cannot pick up a second object while already holding (\w+)", r"\1 already holds \2"),
    (r"(\w+) must be holding (\w+) before", r"\1 does not hold \2"),
    (r"(\w+) must place (\w+) before", r"\1 still holds \2"),
    (r"cannot pick up (\w+); it is already held by (\w+)", r"\2 already holds \1"),
    (r"(\w+) is at unknown location", r"\1 is not at that place"),
    (r"(\w+) is at (\w+) and must use", r"\1 is at \2, not at the place that call needs"),
    (r"resource conflict", "the other robot was using that place"),
    (r"did not contain", "the reply had no valid tool call"),
    (r"missing required arguments|non-empty string|unknown args|Unsupported tool", "the tool name or its arguments were not valid"),
)


def why_refused(reason):
    """The engine's reason as a fact. Its advice on what to do instead is dropped."""
    for pattern, fact in _REASONS:
        match = re.search(pattern, reason or "")
        if match:
            return match.expand(fact)
    return "the rules did not allow it"


def hint(level, composite_task, state, refused=None):
    """The hint for one turn, or None. refused = {"tool", "reason"} for the robot whose call failed."""
    if level <= 0:
        return None
    facts = [f"Not done yet: {'; '.join(unmet(composite_task, state)) or 'nothing'}."]
    if level >= 2 and refused:
        what = f"{refused['tool']} was" if refused.get("tool") else "a reply was"
        facts.append(f"In an earlier try {what} refused: {why_refused(refused['reason'])}.")
    return " ".join(facts)


# --- the failure point ------------------------------------------------------

def failure_point(initial, steps):
    """(steps to replay, refused call or None) for one failed attempt.

    The failure is the first refused call, or STALL calls with no new
    milestone. The replay stops just after the last credited milestone.
    """
    ran, trace = [], {**initial, "steps": []}
    refused, last = None, 0
    for k, s in enumerate(steps):
        if not train_sft._ran(s):
            refused = {"agent": s["agent"], "tool": s["proposal"].get("tool"),
                       "reason": str(s.get("reason") or s.get("sim_error") or "")}
            break
        args = dict(s["proposal"].get("args") or {})
        trace["steps"].append({"step": len(ran), "agent": s["agent"], "tool": s["proposal"]["tool"],
                               "args": args, "reasoning": "live"})
        ran.append(k)
        credited = [i for m in progress.milestones(trace).values() for i in m["credited_at"]]
        last = max([i + 1 for i in credited], default=0)
        if len(ran) - last >= STALL:
            break
    keep = ran[:last]
    if keep:
        run = progress._validator(trace).replay({**trace, "steps": trace["steps"][:last]})
        if run.step_error is not None or run.conflicts or run.protocol or run.blocked:
            keep = []  # the good part does not stand on its own, so start over
    return keep, refused


def _reads(events, agent):
    """For each turn of one robot: did it read the board first?"""
    out, read = [], False
    for e in events:
        if e["agent"] != agent:
            continue
        if e["event"] == "read":
            read = True
        else:
            out.append(read)
            read = False
    return out


def plan_run(run_dir, dataset_root, level):
    """One resume item for each failed plain attempt of one star.py folder."""
    run = Path(run_dir)
    if (run / PLAN).exists():
        raise ValueError(f"{run} already holds resumed tries. Resume plain attempts only.")
    lines = lambda name: [json.loads(l) for l in (run / name).read_text(encoding="utf8").splitlines() if l.strip()]
    trajs, captured = lines("live_sim_trajectories.jsonl"), lines("sft_turns.jsonl")
    train_sft.check_tasks([t["task_name"] for t in trajs])
    boards = json.loads((run / "board_log.json").read_text(encoding="utf8"))
    logs = json.loads((run / "star_log.json").read_text(encoding="utf8"))
    items = []
    for tr, ep in zip(trajs, train_sft.match_episodes(trajs, captured)):
        if ep is None or "steps" not in tr or tr.get("fsm_goal_satisfied"):
            continue
        orig = json.loads((Path(dataset_root) / tr["task_name"] / tr["trajectory_id"]
                           / "original_trajectory.json").read_text(encoding="utf8"))
        initial = {"composite_task": orig["composite_task"], "initial_state": orig["initial_state"]}
        try:
            turns = train_sft.align_turns(tr["steps"], [c for c in captured if c["episode"] == ep])
        except train_sft.AlignError:
            continue
        keep, refused = failure_point(initial, tr["steps"])
        events = boards[logs[ep][0]["board_episode"]]
        reads = {a: _reads(events, a) for a in {s["agent"] for s in tr["steps"]}}
        nth, replay = {}, {}
        for k, s in enumerate(tr["steps"]):
            n = nth[s["agent"]] = nth.get(s["agent"], -1) + 1
            if k in keep:
                replay.setdefault(s["agent"], []).append(
                    {"reply": turns[k]["reply"], "plan": turns[k].get("plan", ""), "read": n < len(reads[s["agent"]]) and reads[s["agent"]][n]})
        items.append({"task": tr["task_name"], "trajectory_id": tr["trajectory_id"], "source_run": run.name,
                      "source_episode": ep, "level": level, "replay": replay, "refused": refused})
    return items


def spread(items, limit):
    """At most `limit` items, taken in turn from each start, in playing order."""
    by_start = {}
    for item in items:
        by_start.setdefault(item["trajectory_id"], []).append(item)
    picked, depth = [], 0
    while len(picked) < min(limit, len(items)):
        picked += [group[depth] for group in by_start.values() if depth < len(group)]
        depth += 1
    chosen = {id(i) for i in picked[:limit]}
    return [i for i in items if id(i) in chosen]


# --- during the resumed run -------------------------------------------------

class Resumer:
    """Feeds the stored replies back, then supplies the hint for each new turn."""

    def __init__(self, items, tasks):
        if len(set(tasks)) != 1 or any(i["task"] != list(tasks)[0] for i in items) or not items:
            raise ValueError("a resume plan needs items, all for the one task in --tasks")
        self.items = items
        self.left = [{a: list(q) for a, q in i["replay"].items()} for i in items]
        self.told = set()

    def select(self, original):
        """Wrap RoboTalk's episode selection: one episode for each item, in plan order."""
        def wrapped(*args, **kwargs):
            out = {}
            for task, rows in original(*args, **kwargs).items():
                by_id = {r["trajectory_id"]: r for r in rows}
                out[task] = [dict(by_id[i["trajectory_id"]]) for i in self.items if i["task"] == task]
            return out
        return wrapped

    def replayed(self, ep):
        """Calls that RoboTalk must not count against the turn budget."""
        return sum(len(q) for q in self.items[ep]["replay"].values()) if 0 <= ep < len(self.items) else 0

    def next_replay(self, ep, agent, trajectory_id):
        if self.items[ep]["trajectory_id"] != trajectory_id:
            raise RuntimeError(f"resume plan is out of step at episode {ep}")
        queue = self.left[ep].get(agent)
        return queue.pop(0) if queue else None

    def hint(self, ep, agent, composite_task, state):
        item = self.items[ep]
        refused = item["refused"] if (item["refused"] or {}).get("agent") == agent and (ep, agent) not in self.told else None
        self.told.add((ep, agent))
        return hint(item["level"], composite_task, state, refused)


# --- less detail over time --------------------------------------------------

def next_level(level, finishes):
    """The hint level after these resumed tries, oldest first, all played at `level`."""
    if len(finishes) < curriculum.WINDOW:
        return level
    won = sum(map(bool, finishes[-curriculum.WINDOW:]))
    if won >= curriculum.MOVE_UP:
        return max(level - 1, 0)
    return min(level + 1, TOP_LEVEL) if won < curriculum.MOVE_BACK else level


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("run")
    p.add_argument("--dataset-root", required=True)
    p.add_argument("--level", type=int, required=True, choices=range(TOP_LEVEL + 1))
    p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int)
    r = sub.add_parser("report")
    r.add_argument("runs", nargs="+")
    args = ap.parse_args()
    if args.command == "plan":
        native.fixture()  # puts the pinned RoboTalk on sys.path
        items = plan_run(args.run, args.dataset_root, args.level)
        items = spread(items, args.limit) if args.limit else items
        Path(args.out).write_text(json.dumps(items, indent=1) + "\n", encoding="utf8")
        print(f"{len(items)} tries, {sum(bool(i['replay']) for i in items)} resume after a milestone")
        return
    for run in map(Path, args.runs):
        level = json.loads((run / PLAN).read_text(encoding="utf8"))[0]["level"]
        records = [json.loads(l) for l in (run / "live_sim_trajectories.jsonl").read_text(encoding="utf8").splitlines() if l]
        for task, t in curriculum.report(records).items():
            print(json.dumps({"task": task, "level": level, "tries": t["attempts"], "finished": t["any"], "clean": t["clean"],
                              "next_level": next_level(level, [r.get("fsm_goal_satisfied") for r in records])}))


if __name__ == "__main__":
    main()
