"""Moved starts for SFT on the team's own play (D020).

Each start is a scene with a few useful moves already done. The moves that
led to it only set where practice begins. They are never shown to the model
and never become training targets.

    python curriculum.py write --stage 1 --out data/curriculum-1
    python curriculum.py report RUN_DIR [RUN_DIR ...]
"""
# D012 D020 T032 W033
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path

import native
import progress
import star

STARTS = Path(__file__).resolve().parent / "splits" / "curriculum_starts.json"
# D030: 21 more practice tasks and 5 that only check for memorising. checked_last_move
# reached the goal in the 3D simulator. It is never written into a scene.
PRACTICE = STARTS.with_name("practice_starts.json")
# D025: never practised, so a gain here is not memorising.
CHECK_TASKS = frozenset({"lemon_seasoning_fish", "serve_steak", "bowl_and_cup", "date_night",
                         "portion_hot_dogs", "portion_yogurt", "prepare_drink_station"})
PREFIX = "start_"  # evaluate.py refuses these scenes
OPEN_STAGES = (1,)  # D021 must be accepted before stage 2 opens
WINDOW, MOVE_UP, MOVE_BACK = 20, 12, 4
LAST_STAGE = 4


class CurriculumError(ValueError):
    """A start or a run that D020 does not allow."""


def load_starts(path=STARTS):
    return json.loads(Path(path).read_text(encoding="utf8"))


def spec_of(task):
    native.fixture()
    name = task.replace("_", "")
    return json.loads((native.ROOT / "robotalk/tasks/specs/verified" / f"{name}.json").read_text(encoding="utf8"))


# D020 D030 T032 T038 W033 W039
def start_state(start, spec=None):
    """The task's initial state after the start's setup moves, checked by the rules engine.

    The moves run one after another. A mirrored start then swaps the two robots.
    """
    spec = spec_of(start["task"]) if spec is None else spec
    state = deepcopy(spec["initial_state"])
    for call in start["setup_calls"]:
        trail = progress.trail({"composite_task": spec["composite_task"], "initial_state": deepcopy(state),
                                "steps": [{"step": 0, "reasoning": "setup", **call}]})
        if (trail["failed"] is not None or trail["conflicts"] or trail["goal_at"] is not None
                or len(trail["commits"]) != 1):
            raise CurriculumError(f"{start['task']}/{start['id']}: the setup moves do not replay cleanly")
        state = trail["final"]
        for agent in state["agents"].values():
            if agent["held_object"]:
                # The simulator places held objects by held_object. It would try to
                # resolve the rules engine's "held_by_agent_0" as a fixture.
                state["objects"][agent["held_object"]]["location"] = None
    if start.get("mirrored"):
        one, two = sorted(state["agents"])
        state["agents"][one], state["agents"][two] = state["agents"][two], state["agents"][one]
    return state


def scene(start):
    """One RoboTalk trajectory file. It has no steps, so nothing can be copied from it."""
    spec = spec_of(start["task"])
    return {"trajectory_id": start["id"], "task": spec["task_goal"], "composite_task": spec["composite_task"],
            "initial_state": start_state(start, spec), "grounding_map": deepcopy(spec["grounding"]),
            "steps": [],
            # RoboTalk allows 4 calls for each count here, for both robots together.
            "evaluation_reference_action_count": 2 * start["steps_left"]}


# D020 D025 D030 T032 T038 W033 W039
def usable(starts, stage, check=False):
    """The starts of one stage: for practice, or with check=True only those of the check tasks."""
    if stage not in OPEN_STAGES:
        raise CurriculumError(f"stage {stage} is closed until D021 is accepted")
    out = [s for s in starts if s["stage"] == stage and s["use"] != "skip" and (s["task"] in CHECK_TASKS) == check]
    star.check_collection_tasks({s["task"] for s in out})
    return out


def write(out, stage, starts=None, check=False):
    """Write the scenes and the manifest of one stage. Returns trajectory ids by task."""
    out, ids = Path(out), {}
    for s in usable(load_starts() if starts is None else starts, stage, check):
        folder = out / s["task"] / s["id"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "original_trajectory.json").write_text(json.dumps(scene(s), indent=1) + "\n", encoding="utf8")
        ids.setdefault(s["task"], []).append(s["id"])
    (out / "manifest.json").write_text(json.dumps({"trajectory_ids_by_task": ids}, indent=1) + "\n", encoding="utf8")
    return ids


def clean_finish(record):
    return bool(record.get("fsm_goal_satisfied")) and not record.get("rejected_total") and not record.get("had_rejection")


def report(records):
    """Finishes per task and per start, and how the attempts ended."""
    tasks = {}
    for r in records:
        t = tasks.setdefault(r["task_name"], {"attempts": 0, "clean": 0, "any": 0, "starts": {}, "ended": Counter()})
        t["attempts"] += 1
        t["clean"] += clean_finish(r)
        t["any"] += bool(r.get("fsm_goal_satisfied"))
        t["ended"][r.get("termination")] += 1
        t["starts"].setdefault(r["trajectory_id"], []).append(int(clean_finish(r)))
    return tasks


# D023 T034 W035
def load_runs(runs):
    """(plain records, hinted records). Only plain ones count for the stages."""
    plain, hinted = [], []
    for run in map(Path, runs):
        rows = (run / "live_sim_trajectories.jsonl").read_text(encoding="utf8").splitlines()
        rows = [json.loads(r) for r in rows if r]
        if any(map(star.server_failed, rows)):
            raise CurriculumError(f"{run}: the model server failed during this run. Play it again.")
        (hinted if (run / "resume_plan.json").exists() else plain).extend(rows)
    return plain, hinted


def may_train(records, tasks):
    """D020 first round: every task needs at least one clean finish, plain or hinted (D023)."""
    done = report(records)
    return all(done.get(t, {}).get("clean", 0) > 0 for t in tasks)


def next_stage(stage, finishes):
    """The stage after these fresh attempts, oldest first, all played at `stage`."""
    if len(finishes) < WINDOW:
        return stage
    won = sum(map(bool, finishes[-WINDOW:]))
    if won >= MOVE_UP:
        return min(stage + 1, LAST_STAGE)
    return max(stage - 1, 1) if won < MOVE_BACK else stage


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write")
    w.add_argument("--stage", type=int, required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--set", choices=("first", "wide", "check"), default="first",
                   help="first: the three first tasks. wide: those and D030's. check: D030's check-only tasks.")
    r = sub.add_parser("report")
    r.add_argument("runs", nargs="+")
    args = ap.parse_args()
    if args.command == "write":
        print(json.dumps({t: len(i) for t, i in write(
            args.out, args.stage, load_starts() + load_starts(PRACTICE) if args.set != "first" else None,
            check=args.set == "check").items()}))
        return
    plain, hinted = load_runs(args.runs)
    print(json.dumps({"plain": report(plain), "hinted": report(hinted)}, indent=1))
    print("MAY_TRAIN", may_train(
        plain + hinted, {s["task"] for s in load_starts()} | {r["task_name"] for r in plain + hinted}))


if __name__ == "__main__":
    main()
