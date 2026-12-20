"""Store and score benchmark runs (D013).

Each run lives in benchmarks/<date>-<name>/ with its manifest, RoboTalk's
raw episode records, the scores and a short summary. The three test tasks
stay sealed: a run that touches one is refused.
"""
# D013 T010 W010
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "benchmarks"
SPLIT = Path(__file__).resolve().parent / "splits" / "sdmas_5_1_3.json"
REQUIRED = ("name", "backend", "model", "robotalk_revision", "settings", "tasks",
            "pod", "started", "ended", "cost_usd")


class BenchError(ValueError):
    """The run cannot be stored as asked."""


def sealed():
    return set(json.loads(SPLIT.read_text(encoding="utf8"))["test"])


def _check_tasks(tasks):
    leak = set(tasks) & sealed()
    if leak:
        raise BenchError(f"test tasks are sealed until checkpoint selection: {sorted(leak)}")


def score(records):
    """Per-task and overall counts from RoboTalk episode records."""
    _check_tasks({r["task_name"] for r in records})
    tasks = {}
    for r in records:
        t = tasks.setdefault(r["task_name"], {"episodes": 0, "error_free": 0, "final": 0,
                                               "goal_sum": 0.0, "rejected_calls": 0, "messages": 0})
        t["episodes"] += 1
        t["final"] += bool(r["fsm_goal_satisfied"])
        t["error_free"] += bool(r["fsm_goal_satisfied"] and not r["had_rejection"])
        t["goal_sum"] += float(r.get("partial_goal_fraction") or 0.0)
        t["rejected_calls"] += int(r.get("rejected_total") or 0)
        t["messages"] += int(r.get("communication_calls") or 0)
    for t in tasks.values():
        t["goal_fraction"] = t.pop("goal_sum") / t["episodes"]
        t["error_free_rate"] = t["error_free"] / t["episodes"]
    n = sum(t["episodes"] for t in tasks.values())
    e = sum(t["error_free"] for t in tasks.values())
    f = sum(t["final"] for t in tasks.values())
    return {"tasks": dict(sorted(tasks.items())),
            "overall": {"episodes": n, "error_free": e, "final": f,
                        "error_free_rate": e / n if n else 0.0, "final_rate": f / n if n else 0.0}}


def summary(manifest, scores):
    lines = [f"# {manifest['name']}", "",
             f"Backend {manifest['backend']}, model {manifest['model']}, RoboTalk {manifest['robotalk_revision'][:7]}.",
             f"Pod {manifest['pod'].get('id')} ({manifest['pod'].get('gpu')}), {manifest['started']} to {manifest['ended']}, cost ${manifest['cost_usd']:.2f}.",
             "", "| Task | Episodes | Error-free | Final | Goal fraction | Rejected calls | Messages |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name, t in scores["tasks"].items():
        lines.append(f"| {name} | {t['episodes']} | {t['error_free']} | {t['final']} | "
                     f"{t['goal_fraction']:.2f} | {t['rejected_calls']} | {t['messages']} |")
    o = scores["overall"]
    lines += ["", f"Overall: {o['error_free']}/{o['episodes']} error-free, {o['final']}/{o['episodes']} reached the goal."]
    return "\n".join(lines) + "\n"


def store(manifest, records, date, root=ROOT):
    missing = [k for k in REQUIRED if k not in manifest]
    if missing:
        raise BenchError(f"manifest is missing {missing}")
    _check_tasks(manifest["tasks"])
    scores = score(records)
    out = Path(root) / f"{date}-{manifest['name']}"
    if out.exists():
        raise BenchError(f"{out} already exists; runs are never overwritten")
    out.mkdir(parents=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf8")
    (out / "trajectories.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in records), encoding="utf8")
    (out / "scores.json").write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n", encoding="utf8")
    (out / "summary.md").write_text(summary(manifest, scores), encoding="utf8")
    return out
