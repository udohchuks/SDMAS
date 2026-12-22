"""The form of one reply: one plan line, then one tool call (D024, D026).

The server holds the model to this form. The model alone picks the plan, the
tool and every argument value. Nothing here knows the goal or the scene.
"""
# D024 D026 T035 W036
import json
import re
from types import SimpleNamespace

PLAN_RULE = ("Before the tool call, write one line with your own plan from what you see now: the next object "
             "moves, soonest first, at most 3. Use this form with real symbolic IDs: "
             "Plan: object_id -> place_id; object_id -> place_id")
_ID = r"[A-Za-z0-9_]{1,30}"
PLAN = rf"Plan: {_ID} -> {_ID}(; {_ID} -> {_ID}){{0,2}}"
TEXT = r"[^<>\n]{1,80}"
OPEN, CLOSE = 248058, 248059  # <tool_call> and </tool_call> in the Qwen3.5 tokenizer, 2B and 4B alike
MESSAGE = r"[^<>\n]{1,300}"  # short enough to end before the 256-token limit


def _value(name, spec):
    if spec.get("type") == "array":  # get_image views: the names are fixed by the tool itself
        item = '"(' + "|".join(map(re.escape, spec["items"]["enum"])) + ')"'
        return rf"\[{item}(, {item}){{0,2}}\]"
    return MESSAGE if name == "message" else TEXT


def call_pattern(tool):
    """One tool's call as the chat template writes it: required arguments, then optional ones."""
    fn = tool["function"]
    params = fn.get("parameters", {})
    props, required = params.get("properties", {}), params.get("required") or []
    out = rf"\n<function={fn['name']}>\n"
    for name in [*required, *(p for p in props if p not in required)]:
        one = rf"<parameter={name}>\n{_value(name, props[name])}\n</parameter>\n"
        out += one if name in required else f"({one})?"
    return out + r"</function>\n"


def structured_outputs(tools):
    """What vLLM needs to hold one reply to the form. The markers are token numbers: vLLM refuses names."""
    return {"structural_tag": json.dumps({"type": "structural_tag", "format": {"type": "sequence", "elements": [
        {"type": "regex", "pattern": PLAN + r"\n\n"},
        {"type": "token", "token": OPEN},
        {"type": "or", "elements": [{"type": "regex", "pattern": call_pattern(t)} for t in tools]},
        {"type": "token", "token": CLOSE}]}})}


def forced(urllib_request):
    """RoboTalk's HTTP module with the form added to each chat request."""
    def request(url, data=None, **kwargs):
        payload = json.loads(data)
        if payload.get("tools"):
            payload["structured_outputs"] = structured_outputs(payload["tools"])
        return urllib_request.Request(url, data=json.dumps(payload).encode("utf-8"), **kwargs)
    return SimpleNamespace(Request=request, urlopen=urllib_request.urlopen)


def plan_of(reply):
    """The plan line RoboTalk keeps beside a reply, or an empty string."""
    match = re.search(PLAN, getattr(reply, "reasoning_text", "") or "")
    return match.group(0) if match else ""


def plan_steps(plan):
    return [tuple(s.split(" -> ")) for s in plan.removeprefix("Plan: ").split("; ")] if plan else []
