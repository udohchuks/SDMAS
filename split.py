"""Frozen 5/1/3 task split ranked by solution length (D012).

RoboTalk has no difficulty labels. Each task's difficulty is the number of
physical skills in the example solution of its verified spec in the pinned
RoboTalk code. Each official list is sorted by that length and cut into
thirds: easy, intermediate, hard. A fixed seed draws the split.
"""
# D012 T006 W006
import json
from pathlib import Path
import random

from native import REV, ROOT, fixture  # noqa: F401  (checks the pinned revision)

SEED = 20261220
MANIFEST = Path(__file__).resolve().parent / "splits" / "sdmas_5_1_3.json"
SPLIT_FILE = "configs/splits/43_train_10_heldout.json"


def official():
    return json.loads((ROOT / SPLIT_FILE).read_text(encoding="utf8"))


def physical_length(trajectory):
    from robotalk.tasks.shared.constants import OBSERVATION_TOOL_NAMES, SOCIAL_TOOL_NAMES
    skip = set(OBSERVATION_TOOL_NAMES) | set(SOCIAL_TOOL_NAMES)
    return sum(1 for s in trajectory["steps"] if s["tool"] not in skip)


def lengths():
    """Physical-step length of every task's example solution, by split slug."""
    fixture()
    out = {}
    for f in sorted((ROOT / "robotalk/tasks/specs/verified").glob("*.json")):
        spec = json.loads(f.read_text(encoding="utf8"))
        out[f.stem] = physical_length(spec["example_trajectory"])
    return out


def _spec_name(slug):
    return slug.replace("_", "")


def thirds(tasks, lens):
    """Sort by length, then name; cut into three near-equal parts."""
    ranked = sorted(tasks, key=lambda t: (lens[_spec_name(t)], t))
    n = len(ranked)
    cuts = [0, round(n / 3), round(2 * n / 3), n]
    return [ranked[cuts[i]:cuts[i + 1]] for i in range(3)]


def freeze(seed=SEED):
    off = official()
    lens = lengths()
    rng = random.Random(seed)
    easy, mid, hard = thirds(off["train_tasks"], lens)
    train = rng.sample(easy, 2) + rng.sample(mid, 2) + rng.sample(hard, 1)
    rest = sorted(set(off["train_tasks"]) - set(train))
    dev = rng.sample(rest, 1)
    test = [rng.choice(phase) for phase in thirds(off["held_out_tasks"], lens)]
    return {"robotalk_revision": REV, "split_file": SPLIT_FILE, "seed": seed,  # D012 T026 W027
            "difficulty": "physical skills in the example solution of the verified spec",
            "lengths": lens, "train": train, "development": dev, "test": test}


if __name__ == "__main__":
    MANIFEST.parent.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(freeze(), indent=2, sort_keys=True) + "\n", encoding="utf8")
    print(MANIFEST.read_text(encoding="utf8"))
