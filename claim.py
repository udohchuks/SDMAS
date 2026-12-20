"""Run python claim.py --backend vllm ... with RoboTalk live evaluation flags.

This entry point owns the communication profile. RoboTalk transports messages
between the two robots. A claim is an intention, never a resource lock.
"""
# D018 T018 W018
import copy
import json
import sys
from unittest.mock import patch

import look_once

MODE = "unguided"
# D018 T020 W021
RULE = """Work together. You succeed only when the whole team finishes the shared task.
Read your teammate's messages before choosing a tool. In their message, 'I' means your teammate.
If they claim an object, leave it to them. Choose a different remaining object or help with a prerequisite.
Example: if the goal needs A and B and your teammate takes B, your job is A.
Use communicate to announce your part starting with 'I will' with exact object and fixture IDs. Either robot can start.
Act on your next turn without waiting for a reply. Do not repeat a claim or send acknowledgements.
Send a short update when your part is finished, your plan changes, or you are blocked. Say what changed and what help you need.
Only report confirmed results. When freeing a shared resource, include its exact ID in releases. Reserve wait_for_signal for a required release."""


def reminder(prompt, actor):
    """Resurface the latest incoming intent from RoboTalk's private history."""
    goal = next((line.removeprefix("Task instruction: ") for line in prompt.splitlines()
                 if line.startswith("Task instruction: ")), "")
    history = prompt.partition("Previous executed symbolic action history:\n")[2]
    other = "agent_1" if actor == "agent_0" else "agent_0"
    prefix = f"- agent={other} tool=communicate args="
    for line in reversed(history.splitlines()):
        if not goal or not line.startswith(prefix):
            continue
        try:
            args = json.loads(line[len(prefix):])
        except ValueError:  # A rejected step has a trailing FAILED suffix.
            continue
        message = args.get("message", "").strip()
        # D018 T021 W022: posts are public, so the stored recipient does not matter.
        if not message.lower().startswith(("i will ", "i'll ")):
            return ""
        note = (f'Your teammate says: "{message}"\n'
                "That is THEIR work. Exclude their object from your choices.\n"
                f"Shared goal: {goal}\n"
                f"You are {actor}. Which object is left for YOU? Use that other object ID. If there is only one object, help with a prerequisite instead.")
        mine = f"- agent={actor} tool=communicate args="
        claimed = any(l.startswith(mine) and "FAILED" not in l for l in history.splitlines())
        if not claimed:
            note += "\nYou have not announced your part yet: use communicate now, starting with 'I will'."
        return note
    return ""


def adapt(feature):
    result = look_once.adapt(feature)
    actor = feature.get("agent_id")
    if actor in ("agent_0", "agent_1"):
        partner = "agent_1" if actor == "agent_0" else "agent_0"
        look_once._add_text(result["messages"][0],
                            f"You are {actor}. Your teammate is {partner}. "
                            "Your messages go to a public board that every robot reads.")
        user = next(m for m in reversed(result["messages"]) if m["role"] == "user")
        content = user["content"]
        prompt = content if isinstance(content, str) else "\n".join(
            item["text"] for item in content if item["type"] == "text")
        note = reminder(prompt, actor)
        if note:
            look_once._add_text(user, note)
    look_once._add_text(result["messages"][0], RULE)
    result["tool_schemas"] = public_schemas(result.get("tool_schemas", []))
    return result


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
    if not isinstance(payload, dict) or payload.get("name") != "communicate":
        return reply
    others = [a for a in agents if a != actor]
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

    generate = live.VllmPolicy.generate

    def with_claim(self, feature):
        return broadcast(generate(self, adapt(feature)), feature.get("agent_id"))

    argv = [sys.argv[0], *arguments(sys.argv[1:])]
    with patch.object(live.VllmPolicy, "generate", with_claim), patch.object(sys, "argv", argv):
        live.main()


if __name__ == "__main__":
    main()
