"""Run from SDMAS with the pinned RoboTalk repository beside it."""
# D004 T002 W001
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent / "robotalk"
REV = "f853248dfdadd1bb09639c528ad65ecfda26adb9"


def fixture():
    head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True)
    if head.strip() != REV:
        raise RuntimeError(f"Expected RoboTalk {REV}")
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    path = ROOT / "tests/data/render_fixture/add_lemon_to_fish/traj_000000/original_trajectory.json"
    trace = json.loads(path.read_text(encoding="utf8"))
    return trace


def replay(keep_closed=False):
    trace = fixture()
    from robotalk.tasks.shared.concurrent_fsm import ConcurrentTaskValidator
    from robotalk.tasks.shared.types import TaskInstance
    from robotalk.tasks.specs import load_task_spec
    from robotalk.tasks.specs.runtime import SpecDrivenTaskValidator
    if keep_closed:
        step = next(s for s in trace["steps"] if s["tool"] == "open_hinged_part")
        step.update(tool="get_image", args={"views": ["top_view"]})
    task = load_task_spec(trace["composite_task"])
    validator = SpecDrivenTaskValidator(task, TaskInstance(initial_state=trace["initial_state"]))
    return ConcurrentTaskValidator(validator).replay(trace)
