"""Leaderless prompted run: agree by message, then act (D016).

Both robots are equal. On top of the look-once wrapper (D015), the system
message tells them to agree by message on who does which part before acting.
Run it in RoboTalk's leaderless mode:

    python agree.py --communication-mode intermediate ...   # live_sim_eval flags

`tool_quality(records)` scores tool calls from RoboTalk episode records.
"""
# D016 T013 W015
from collections import Counter

import look_once

AGREE_RULE = ("You and your partner are equal teammates; neither of you is in charge. "
              "Before your first physical action, send your partner a message that "
              "says which part of the task you will do, using exact object and fixture "
              "IDs, and read their reply. If you both claim the same part, change yours. "
              "Then do only your agreed part, and message your partner when you finish "
              "or need a shared space.")
OBSERVE_OR_TALK = {"get_image", "communicate", "wait_for_signal"}


def adapt(feature):
    f = look_once.adapt(feature)
    look_once._add_text(f["messages"][0], AGREE_RULE)
    return f


def tool_quality(records):
    q = {"replies": 0, "valid_tool_calls": 0, "physical_proposed": 0, "physical_accepted": 0}
    by_tool, causes = {}, Counter()
    for r in records:
        for s in r["steps"]:
            q["replies"] += 1
            tool = s["proposal"].get("tool")
            if not tool:
                continue
            q["valid_tool_calls"] += 1
            if tool in OBSERVE_OR_TALK:
                continue
            # RoboTalk rejects a call when it is illegal or the simulator fails it.
            ok = (s.get("legal") is not False and s.get("executed") is not False
                  and s.get("sim_success") is not False)
            t = by_tool.setdefault(tool, {"proposed": 0, "accepted": 0})
            t["proposed"] += 1
            t["accepted"] += ok
            q["physical_proposed"] += 1
            q["physical_accepted"] += ok
            if not ok:
                causes[str(s.get("reason") or s.get("sim_error"))[:100]] += 1
    q["by_tool"] = dict(sorted(by_tool.items()))
    q["physical_rejections"] = dict(causes.most_common(8))
    return q


def main():
    import sys
    from robotalk.evaluation import live_sim_eval as lse

    generate = lse.VllmPolicy.generate
    lse.VllmPolicy.generate = lambda self, feature: generate(self, adapt(feature))
    sys.argv = [sys.argv[0], *look_once.arguments(sys.argv[1:])]  # D005 T025 W026
    lse.main()


if __name__ == "__main__":
    main()
