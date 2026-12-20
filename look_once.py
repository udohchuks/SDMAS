"""Run RoboTalk's live evaluation with the look-once prompt (D015).

The untrained model spent most turns calling get_image. This wrapper changes
each request before it reaches vLLM: it adds one rule to the system message,
removes get_image on a turn that already has pictures, and sends at most 3
pictures. RoboTalk itself is not edited.

    python look_once.py --backend vllm ...   # same flags as live_sim_eval
"""
# D015 T012 W013
from copy import deepcopy

MAX_PICTURES = 3
RULE = ("Call get_image at most once before each action, with at most 3 views. "
        "When pictures are attached, do not call get_image again: choose a "
        "communicate, wait or physical action.")
ACT_NOW = ("Pictures are attached for this turn. Use them and the history to "
           "choose your next action now; get_image is not available this turn.")


def _add_text(message, line):
    content = message.get("content")
    if isinstance(content, list):
        content.append({"type": "text", "text": "\n" + line})
    else:
        message["content"] = f"{content or ''}\n{line}"


def adapt(feature):
    f = deepcopy(feature)
    messages = f["messages"]
    _add_text(messages[0], RULE)
    # D015 T025 W026: the last message may be the user turn itself.
    user = next((m for m in reversed(messages) if m.get("role") == "user"), None)
    if user is None:
        return f
    if len(f["image_paths"]) > MAX_PICTURES and isinstance(user.get("content"), list):
        kept, out = 0, []
        for item in user["content"]:
            if item.get("type") == "image":
                kept += 1
                if kept > MAX_PICTURES:
                    continue
            out.append(item)
        user["content"] = out
        f["image_paths"] = f["image_paths"][:MAX_PICTURES]
    if f["image_paths"]:
        f["tool_schemas"] = [t for t in f["tool_schemas"] if t["function"]["name"] != "get_image"]
        _add_text(user, ACT_NOW)
    return f


# D005 T025 W026
def arguments(args, default="intermediate"):
    """Leaderless wrappers never run RoboTalk's coordinator-led full mode."""
    mode = None
    for n, arg in enumerate(args):
        if arg == "--communication-mode":
            mode = args[n + 1] if n + 1 < len(args) else ""
        elif arg.startswith("--communication-mode="):
            mode = arg.split("=", 1)[1]
    if mode == "full":
        raise ValueError("full mode keeps the coordinator; use a leaderless mode")
    return list(args) if mode is not None else [*args, "--communication-mode", default]


def main():
    import sys
    from robotalk.evaluation import live_sim_eval as lse

    generate = lse.VllmPolicy.generate
    lse.VllmPolicy.generate = lambda self, feature: generate(self, adapt(feature))
    sys.argv = [sys.argv[0], *arguments(sys.argv[1:])]
    lse.main()


if __name__ == "__main__":
    main()
