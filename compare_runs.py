"""Compare stored near-finish runs start by start (D028).

    python compare_runs.py RUNS_DIR NAME [NAME ...]      # folders NAME-<task>/

Prints finishes, clean finishes, refused calls and plan quality per task, then
the sign test between the first two names over starts, because attempts from
one start are not independent.
"""
# D028 T037 W038
from collections import defaultdict
import json
from math import comb
from pathlib import Path
import sys

import star
import turn_form


def _lines(path):
    return [json.loads(l) for l in path.read_text(encoding="utf8").splitlines() if l.strip()]


def read(root, name):
    """Per task and start: one (finished, clean, calls, refused, plans, real plans) per attempt."""
    out = defaultdict(list)
    for run in sorted(Path(root).glob(f"{name}-*")):
        if not (run / "live_sim_trajectories.jsonl").exists():
            continue
        turns = defaultdict(list)
        for t in _lines(run / "sft_turns.jsonl"):
            turns[t["episode"]].append(t)
        for ep, tr in enumerate(_lines(run / "live_sim_trajectories.jsonl")):
            if star.server_failed(tr):
                raise ValueError(f"{run}: the model server failed during this run. Play it again.")
            steps, own = tr.get("steps", []), turns.get(ep, [])
            refused = sum(s.get("legal") is False or not s.get("executed") for s in steps)
            done = bool(tr.get("fsm_goal_satisfied"))
            plans = [t.get("plan", "") for t in own]
            out[tr["task_name"], tr["trajectory_id"]].append({
                "finished": done, "clean": done and not refused, "calls": len(steps), "refused": refused,
                "plans": len(plans), "real": sum(real_ids(p, t) for p, t in zip(plans, own))})
    return out


def real_ids(plan, turn):
    """Whether every name in the plan is an ID in the prompt's own scene."""
    text = json.dumps(turn["messages"])
    names = {n for step in turn_form.plan_steps(plan) for n in step}
    return bool(names) and all(f'\\"{n}\\": {{' in text for n in names)


def table(runs):
    rows = defaultdict(lambda: defaultdict(int))
    for (task, _), attempts in runs.items():
        for key in (task, "all"):
            rows[key]["starts"] += 1
            rows[key]["starts with a finish"] += any(a["finished"] for a in attempts)
            rows[key]["attempts"] += len(attempts)
            for a in attempts:
                for k, v in a.items():
                    rows[key][k] += v
    return {k: dict(v) for k, v in rows.items()}


def sign_test(one, two, what="finished"):
    """Starts where each side is better, and the two-sided chance of a split this uneven."""
    diff = [sum(a[what] for a in two[s]) / len(two[s]) - sum(a[what] for a in one[s]) / len(one[s])
            for s in one.keys() & two.keys()]
    up, down = sum(d > 0 for d in diff), sum(d < 0 for d in diff)
    n = up + down
    p = min(1.0, 2 * sum(comb(n, k) for k in range(max(up, down), n + 1)) / 2 ** n) if n else 1.0
    return {"second better": up, "first better": down, "same": len(diff) - n, "p": round(p, 4)}


def main():
    root, names = sys.argv[1], sys.argv[2:]
    runs = {n: read(root, n) for n in names}
    for n in names:
        print(f"== {n}")
        for task, r in sorted(table(runs[n]).items()):
            print(f"  {task}: {r}")
    if len(names) > 1:
        for what in ("finished", "clean"):
            print(f"{names[0]} against {names[1]}, {what}:", sign_test(runs[names[0]], runs[names[1]], what))


if __name__ == "__main__":
    main()
