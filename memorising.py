"""Checks for memorising, before and after a training round (D025).

    python memorising.py RUNS_DIR BEFORE AFTER

Before: trim() and problems() keep one task or one move from filling a pass.
After: folders BEFORE-<group>-<task>/ and AFTER-<group>-<task>/ hold the same
starts, seeds and attempts, for the groups in GROUPS. This is a warning check,
never a test result.
"""
# D025 T039 W040
from collections import Counter
import json
import sys

import compare_runs

MAX_SHARE = 0.10
MAX_REPEAT = 3
MIN_PROMPTS = 10
PRACTICE_LAYOUT = 11  # every practice run so far. The check plays another one.
# practised starts, practised tasks in an unseen kitchen, tasks that are never practised
GROUPS = ("practised", "layout", "other")


def _prompt(ex):
    return json.dumps(ex["messages"], sort_keys=True)


def spread(examples):
    """Per task: examples, share of the pass, distinct prompts, and the most repeated move."""
    out = {}
    for task in sorted({ex["task"] for ex in examples}):
        own = [ex for ex in examples if ex["task"] == task]
        out[task] = {"examples": len(own), "share": round(len(own) / len(examples), 3),
                     "prompts": len({_prompt(ex) for ex in own}),
                     "top_repeat": Counter(ex["target_text"] for ex in own).most_common(1)[0][1]}
    return out


def _first(examples, key, limit):
    seen, out = Counter(), []
    for ex in examples:
        seen[key(ex)] += 1
        if seen[key(ex)] <= limit:
            out.append(ex)
    return out


def trim(examples):
    """Drop repeats over MAX_REPEAT, then the surplus of any task over MAX_SHARE.

    Fewer than ten tasks can never meet the share limit. Those are left as they
    are, and problems() reports them.
    """
    out = _first(examples, lambda ex: (ex["task"], ex["target_text"]), MAX_REPEAT)
    counts = Counter(ex["task"] for ex in out).values()
    for limit in range(max(counts, default=0), 0, -1):
        if limit <= MAX_SHARE * sum(min(c, limit) for c in counts) + 1e-9:
            return _first(out, lambda ex: ex["task"], limit)
    return out


def problems(examples):
    """Every D025 limit this pass breaks. Training starts only when there are none."""
    if not examples:
        return ["the pass is empty"]
    out = []
    for task, s in spread(examples).items():
        if s["examples"] > MAX_SHARE * len(examples) + 1e-9:
            out.append(f"{task}: {s['share']:.0%} of the pass, the limit is {MAX_SHARE:.0%}")
        if s["top_repeat"] > MAX_REPEAT:
            out.append(f"{task}: one move appears {s['top_repeat']} times, the limit is {MAX_REPEAT}")
        if s["prompts"] < MIN_PROMPTS:
            out.append(f"{task}: {s['prompts']} distinct prompts, at least {MIN_PROMPTS} are needed")
    return out


def check_layout(records):
    """The unseen kitchen of the check must never supply training examples."""
    other = {r["scene"]["layout"] for r in records if r.get("scene")} - {PRACTICE_LAYOUT}
    if other:
        raise ValueError(f"kitchen layouts {sorted(other)} cannot enter SFT (D025)")


def verdict(before, after):
    """Compare both models per group. `before` and `after` map a group to compare_runs.read()."""
    out = {}
    for g in GROUPS:
        one, two = before[g], after[g]
        if not one or {s: len(a) for s, a in one.items()} != {s: len(a) for s, a in two.items()}:
            raise ValueError(f"{g}: both models must play the same starts the same number of times")
        test = compare_runs.sign_test(one, two)
        out[g] = {**test, "improved": test["second better"] > test["first better"]}
    out["memorising"] = out["practised"]["improved"] and not (out["layout"]["improved"] or out["other"]["improved"])
    return out


def main():
    root, one, two = sys.argv[1:4]
    v = verdict(*({g: compare_runs.read(root, f"{name}-{g}") for g in GROUPS} for name in (one, two)))
    print(json.dumps(v, indent=1))
    print("MEMORISING: stop, and add tasks or scenes" if v["memorising"] else "no sign of memorising")


if __name__ == "__main__":
    main()
