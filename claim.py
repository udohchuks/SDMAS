"""Run python claim.py --backend vllm ... with RoboTalk live evaluation flags.

This entry point owns the communication profile. RoboTalk transports messages
between the two robots. A claim is an intention, never a resource lock.
"""
# D018 T018 W018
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
        if args.get("to") != actor or not message.lower().startswith(("i will ", "i'll ")):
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
                            f"You are {actor}. Use communicate to send messages only to {partner}.")
        user = next(m for m in reversed(result["messages"]) if m["role"] == "user")
        content = user["content"]
        prompt = content if isinstance(content, str) else "\n".join(
            item["text"] for item in content if item["type"] == "text")
        note = reminder(prompt, actor)
        if note:
            look_once._add_text(user, note)
    look_once._add_text(result["messages"][0], RULE)
    return result


def arguments(args):
    if any(arg.split("=", 1)[0] == "--communication-mode" for arg in args):
        raise ValueError("claim.py sets the communication profile automatically")
    return [*args, "--communication-mode", MODE]


def main():
    from robotalk.evaluation import live_sim_eval as live

    generate = live.VllmPolicy.generate

    def with_claim(self, feature):
        return generate(self, adapt(feature))

    argv = [sys.argv[0], *arguments(sys.argv[1:])]
    with patch.object(live.VllmPolicy, "generate", with_claim), patch.object(sys, "argv", argv):
        live.main()


if __name__ == "__main__":
    main()
