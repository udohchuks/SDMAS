"""Paired evaluation of prompted and trained teams (D011).

Both conditions must run the same held-out scenes under the same settings.
A scene counts as solved only for a complete job with no rejected call.
Checkpoint selection reads development scenes only.
"""
# D011 T009 W009


class EvaluationError(ValueError):
    """The two runs cannot be compared fairly."""


def solved(result):
    return bool(result["complete"]) and result["rejected_calls"] == 0


def _rate(keys, results):
    n = len(keys)
    s = sum(1 for k in keys if solved(results[k]))
    return {"solved": s, "scenes": n, "rate": s / n if n else 0.0}


def compare(prompted, trained):
    """Per-task and overall rates, paired change in points, one-sided wins."""
    a, b = prompted["results"], trained["results"]
    if set(a) != set(b):
        raise EvaluationError("the two runs must cover the same scenes")
    if prompted["settings"] != trained["settings"]:
        raise EvaluationError("budgets, board rules, temperature and seeds must match")
    keys = sorted(a)
    tasks = {}
    for task in sorted({k[0] for k in keys}):
        ks = [k for k in keys if k[0] == task]
        p, t = _rate(ks, a), _rate(ks, b)
        tasks[task] = {"prompted": p, "trained": t, "change_pp": 100 * (t["rate"] - p["rate"])}
    p, t = _rate(keys, a), _rate(keys, b)
    return {"tasks": tasks,
            "overall": {"prompted": p, "trained": t, "change_pp": 100 * (t["rate"] - p["rate"])},
            "only_trained": [k for k in keys if solved(b[k]) and not solved(a[k])],
            "only_prompted": [k for k in keys if solved(a[k]) and not solved(b[k])],
            "trained_label": "SFT + RL" if trained["includes_rl"] else "SFT-only"}


# D011 T026 W027
def from_live(records):
    """RoboTalk live records as results keyed by (task, trajectory)."""
    out = {}
    for r in records:
        key = (r["task_name"], r["trajectory_id"])
        if str(r["trajectory_id"]).startswith("start_"):  # D020 T032 W033
            raise EvaluationError(f"scene {key} is a moved practice start")
        if key in out:
            raise EvaluationError(f"scene {key} appears twice")
        out[key] = {"complete": bool(r["fsm_goal_satisfied"]),
                    "rejected_calls": int(r.get("rejected_total") or 0)}
    return out


def select_checkpoint(dev_scores, test_tasks):
    """Best mean development score; ties go to the earlier checkpoint."""
    held = set(test_tasks)
    best, best_score = None, None
    scenes = None
    for name, scores in dev_scores.items():
        if not scores:  # D011 T026 W027
            raise EvaluationError(f"{name} has no development scores")
        if scenes is None:
            scenes = set(scores)
        elif set(scores) != scenes:
            raise EvaluationError(f"{name} was scored on different development scenes")
        if any(scene[0] in held for scene in scores):
            raise EvaluationError(f"{name} was scored on a held-out task")
        mean = sum(scores.values()) / len(scores)
        if best_score is None or mean > best_score:
            best, best_score = name, mean
    return best
