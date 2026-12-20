"""SDMAS profile for the pinned RoboTalk symbolic validator."""
# D005 T001 W002
from native import fixture


def prompt(agent, goal):
    return f"You are {agent}. Shared goal: {goal}. Decide how to divide work together. You may act or communicate first."


def build(trace=None, mode="unguided"):
    if trace is None:
        trace = fixture()
    if mode not in ("full", "unguided"):
        raise ValueError(mode)
    from robotalk.tasks.shared.concurrent_fsm import ConcurrentTaskValidator
    from robotalk.tasks.shared.types import TaskInstance
    from robotalk.tasks.specs import load_task_spec
    from robotalk.tasks.specs.runtime import SpecDrivenTaskValidator
    from robotalk.training.communication_profiles import apply_communication_profile, get_communication_profile

    profile = get_communication_profile(mode)
    spec = load_task_spec(trace["composite_task"])
    instance = TaskInstance(initial_state=trace["initial_state"])
    validator = SpecDrivenTaskValidator(spec, instance)
    if mode != "full":
        tools = apply_communication_profile(validator.allowed_tool_specs, mode)
        tools["communicate"].get("tool_arg_types", {}).pop("coordination_phase", None)
        validator = SpecDrivenTaskValidator(spec, instance, allowed_tool_specs_override=tools)
        validator.coordinator_id = None
    return ConcurrentTaskValidator(validator, require_initial_communication=profile.require_initial_communication)
