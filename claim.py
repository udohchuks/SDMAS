"""Run python claim.py --backend vllm ... with RoboTalk live evaluation flags.

This entry point owns the communication profile. RoboTalk transports messages
between the two robots. A claim is an intention, never a resource lock.
"""
# D018 T018 W018
import copy
import json
import re
import sys
from unittest.mock import patch

import liveboard
import look_once
import turn_form

MODE = "unguided"
# D018 T020 W021
RULE = """Work together. You succeed only when the whole team finishes the shared task.
Posts go on a shared board. Your prompt shows how many teammate posts you have not read. Call read_messages to read them before choosing a tool. In a teammate's post, 'I' means your teammate.
If they claim an object, leave it to them. Choose a different remaining object or help with a prerequisite.
Example: if the goal needs A and B and your teammate takes B, your job is A.
Use communicate to announce your part starting with 'I will' with exact object and fixture IDs. Either robot can start.
Act on your next turn without waiting for a reply. Do not repeat a claim or send acknowledgements.
Send a short update when your part is finished, your plan changes, or you are blocked. Say what changed and what help you need.
Only report confirmed results. When freeing a shared resource, include its exact ID in releases. Reserve wait_for_signal for a required release."""


# D022 D027 T033 T035 W034 W036
def fact_lines(state, actor):
    """What each robot holds, where the acting robot is, and what the fixtures are called.

    Facts only: never a next move, a goal condition or the partner's place.
    """
    if state is None:
        return None
    me = state.agents[actor]
    place = me.location if me.location in state.fixtures else "no fixture"
    lines = [f"Right now: you hold {me.held_object or 'nothing'} and are at {place}. " + " ".join(
        f"{name} holds {agent.held_object or 'nothing'}."
        for name, agent in sorted(state.agents.items()) if name != actor)]
    kinds = {name: str(f.get("fixture_type") or name) for name, f in state.fixtures.items()}
    names = [f"{name} is {'the' if list(kinds.values()).count(kind) == 1 else 'a'} {kind.replace('_', ' ')}."
             for name, kind in sorted(kinds.items()) if name != kind]
    if names:
        lines.append("Names: " + " ".join(names))
    return "\n".join(lines)


def adapt(feature, board_text=None, offer_read=False, facts=None):
    """Prompt for one robot. board_text comes from liveboard; no teammate text is injected (D006)."""
    result = look_once.adapt(feature)
    actor = feature.get("agent_id")
    if actor in ("agent_0", "agent_1"):
        partner = "agent_1" if actor == "agent_0" else "agent_0"
        look_once._add_text(result["messages"][0],
                            f"You are {actor}. Your teammate is {partner}. "
                            "Your messages go to a public board that every robot reads.")
    look_once._add_text(result["messages"][0], RULE)
    result["tool_schemas"] = public_schemas(result.get("tool_schemas", []))
    for message in result["messages"]:
        hide_recipients(message)
    if board_text:
        if not offer_read:  # D006 T031 W032: never name a tool that is not offered
            board_text = board_text.replace(liveboard.READ_HINT, "")
        user = next(m for m in reversed(result["messages"]) if m["role"] == "user")
        look_once._add_text(user, board_text)
    user = next(m for m in reversed(result["messages"]) if m["role"] == "user")
    if facts:
        look_once._add_text(user, facts)
    look_once._add_text(user, turn_form.PLAN_RULE)  # D024 T035 W036
    if offer_read:
        # D006 T022 W023: optional, free read of the shared board.
        result["tool_schemas"] = [*result["tool_schemas"], liveboard.READ_TOOL]
    return result


# D018 T021 W022: RoboTalk stores a recipient; the model must never see one.
_HISTORY = re.compile(r"^(\s*- agent=\S+ tool=communicate args=)(.*)$")


def _strip_line(line):
    """Drop "to" from the JSON args of one communicate history line (T024)."""
    match = _HISTORY.match(line)
    if not match:
        return line
    try:
        args, end = json.JSONDecoder().raw_decode(match.group(2))
    except ValueError:
        return line
    if not isinstance(args, dict) or "to" not in args:
        return line
    args = {k: v for k, v in args.items() if k != "to"}
    return (match.group(1) + json.dumps(args, ensure_ascii=True, separators=(",", ":"))
            + match.group(2)[end:])


def _strip(text):
    return "\n".join(_strip_line(line) for line in text.split("\n"))


def hide_recipients(message):
    content = message.get("content")
    if isinstance(content, str):
        message["content"] = _strip(content)
    elif isinstance(content, list):
        for item in content:
            if item.get("type") == "text":
                item["text"] = _strip(item["text"])


# D018 T021 W022
def public_schemas(schemas):
    """Show communicate as a public post: the model never names a recipient."""
    out = []
    for schema in schemas:
        if schema.get("function", {}).get("name") == "communicate":
            schema = copy.deepcopy(schema)
            fn = schema["function"]
            fn["description"] = ("Post a message to the public board that every robot reads. "
                                 "The optional releases argument names one exact symbolic object or fixture ID being released.")
            params = fn.setdefault("parameters", {})
            params.get("properties", {}).pop("to", None)
            if "required" in params:
                params["required"] = [r for r in params["required"] if r != "to"]
            message = params.get("properties", {}).get("message")
            if message:
                message["description"] = "Short natural-language coordination message for the team."
        out.append(schema)
    return out


def _same_kind(reply, text):
    """Rebuilt text keeps the reply's class and diagnostics (T024)."""
    if type(reply) is str:
        return text
    out = str.__new__(type(reply), text)
    out.__dict__.update(getattr(reply, "__dict__", {}))
    return out


# D018 T021 T024 W022 W025
def broadcast(reply, actor, agents=("agent_0", "agent_1")):
    """Address every communicate call to the other robot before RoboTalk sees it."""
    if not isinstance(reply, str) or actor not in agents:
        return reply
    other = [a for a in agents if a != actor][0]  # two robots: the other one is everyone else
    parts, rest, changed = [], str(reply), False
    while "<tool_call>" in rest:
        head, after = rest.split("<tool_call>", 1)
        if "</tool_call>" not in after:
            break
        body, rest = after.split("</tool_call>", 1)
        block = "<tool_call>" + body + "</tool_call>"
        try:
            payload = json.loads(body)
        except ValueError:
            payload = None
        if (isinstance(payload, dict) and payload.get("name") == "communicate"
                and isinstance(payload.get("arguments", {}), dict)):
            payload["arguments"] = {**payload.get("arguments", {}), "to": other}
            block = "<tool_call>\n" + json.dumps(payload) + "\n</tool_call>"
            changed = True
        parts.append(head + block)
    if not changed:
        return reply
    return _same_kind(reply, "".join(parts) + rest)


def arguments(args):
    if any(arg.split("=", 1)[0] == "--communication-mode" for arg in args):
        raise ValueError("claim.py sets the communication profile automatically")
    return [*args, "--communication-mode", MODE]


def main():
    from robotalk.evaluation import live_sim_eval as live
    from robotalk.tasks.shared import scheduling  # live_sim_eval imports it per episode

    generate = live.VllmPolicy.generate
    mirror_init, current = live.FsmMirror.__init__, {}

    def keep_mirror(self, *args, **kwargs):
        mirror_init(self, *args, **kwargs)
        current["mirror"] = self

    board = liveboard.LiveBoard(defer_posts=True)  # D006 T027: publish only accepted posts

    # D006 T022 W023: every live turn goes through the shared board.
    def with_board(self, feature):
        actor = feature.get("agent_id")
        mirror = current.get("mirror")
        facts = fact_lines(mirror.runtime_state, actor) if mirror else None  # D022 D027
        reply = board.turn(actor, lambda text, offer: generate(self, adapt(feature, text, offer, facts)))
        return broadcast(reply, actor)

    argv = [sys.argv[0], *arguments(sys.argv[1:])]
    with patch.object(live.VllmPolicy, "generate", with_board), \
            patch.object(live.FsmMirror, "__init__", keep_mirror), \
            patch.object(live, "urllib_request", turn_form.forced(live.urllib_request)), \
            patch.object(scheduling, "ConcurrentScheduler", liveboard.ticking(scheduling.ConcurrentScheduler, board)), \
            patch.object(live.AgentRuntime, "deliver", liveboard.private_deliver(live.AgentRuntime.deliver, board)), \
            patch.object(sys, "argv", argv):
        try:
            live.main()
        finally:
            out = next((a.split("=", 1)[1] for a in argv if a.startswith("--output-dir=")), None)
            if out is None and "--output-dir" in argv:
                out = argv[argv.index("--output-dir") + 1]
            if out:
                from pathlib import Path
                Path(out).mkdir(parents=True, exist_ok=True)
                (Path(out) / "board_log.json").write_text(json.dumps(board.episodes, indent=1), encoding="utf8")


if __name__ == "__main__":
    main()
