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


def adapt(feature, board_text=None, offer_read=False):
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
        user = next(m for m in reversed(result["messages"]) if m["role"] == "user")
        look_once._add_text(user, board_text)
    if offer_read:
        # D006 T022 W023: optional, free read of the shared board.
        result["tool_schemas"] = [*result["tool_schemas"], liveboard.READ_TOOL]
    return result


# D018 T021 W022: RoboTalk stores a recipient; the model must never see one.
_RECIPIENT = re.compile(r'"to":\s*"[^"]*",\s*|,\s*"to":\s*"[^"]*"|"to":\s*"[^"]*"')


def _strip(text):
    return "\n".join(_RECIPIENT.sub("", line) if "tool=communicate" in line else line
                     for line in text.split("\n"))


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


def broadcast(reply, actor, agents=("agent_0", "agent_1")):
    """Address a communicate call to every other robot before RoboTalk sees it."""
    if not isinstance(reply, str) or "<tool_call>" not in reply or "</tool_call>" not in reply:
        return reply
    head, rest = reply.split("<tool_call>", 1)
    body, tail = rest.split("</tool_call>", 1)
    try:
        payload = json.loads(body)
    except ValueError:
        return reply
    if not isinstance(payload, dict) or payload.get("name") != "communicate" or actor not in agents:
        return reply
    others = [a for a in agents if a != actor]
    if not isinstance(payload.get("arguments") or {}, dict):
        return reply
    args = dict(payload.get("arguments") or {})
    args["to"] = others[0]  # RoboTalk delivers to one ID; two robots make that everyone else.
    payload["arguments"] = args
    return head + "<tool_call>\n" + json.dumps(payload) + "\n</tool_call>" + tail


def arguments(args):
    if any(arg.split("=", 1)[0] == "--communication-mode" for arg in args):
        raise ValueError("claim.py sets the communication profile automatically")
    return [*args, "--communication-mode", MODE]


def main():
    from robotalk.evaluation import live_sim_eval as live
    from robotalk.tasks.shared import scheduling  # live_sim_eval imports it per episode

    generate = live.VllmPolicy.generate
    board = liveboard.LiveBoard()

    # D006 T022 W023: every live turn goes through the shared board.
    def with_board(self, feature):
        actor = feature.get("agent_id")
        reply = board.turn(actor, lambda text, offer: generate(self, adapt(feature, text, offer)))
        return broadcast(reply, actor)

    argv = [sys.argv[0], *arguments(sys.argv[1:])]
    with patch.object(live.VllmPolicy, "generate", with_board), \
            patch.object(scheduling, "ConcurrentScheduler", liveboard.ticking(scheduling.ConcurrentScheduler, board)), \
            patch.object(live.AgentRuntime, "deliver", liveboard.private_deliver(live.AgentRuntime.deliver)), \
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
