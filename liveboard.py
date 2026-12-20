"""Run board.Board inside RoboTalk live evaluation (D006).

One decision cycle of RoboTalk's concurrent loop is one board tick. Posts
commit when the next cycle starts, so nobody reads a post in the cycle it
was written. Each prompt shows only the unread count. read_messages is an
optional, free call, allowed once per cycle; it never reaches RoboTalk.
Release keys still travel through RoboTalk's scheduler.
"""
# D006 D018 T022 W023
import json
import threading

from board import Board

AGENTS = ("agent_0", "agent_1")

READ_TOOL = {"type": "function", "function": {
    "name": "read_messages",
    "description": ("Read the teammate posts on the public board that you have not read yet. "
                    "It is free: it takes no time and moves nothing. You may call it once per cycle."),
    "parameters": {"type": "object", "properties": {}, "required": []}}}


def tool_call(reply):
    """Return (name, arguments) of the first tool call in a reply, else (None, None)."""
    if not isinstance(reply, str) or "<tool_call>" not in reply or "</tool_call>" not in reply:
        return None, None
    body = reply.split("<tool_call>", 1)[1].split("</tool_call>", 1)[0]
    try:
        payload = json.loads(body)
    except ValueError:
        return None, None
    if not isinstance(payload, dict):
        return None, None
    args = payload.get("arguments")
    return payload.get("name"), args if isinstance(args, dict) else {}


class LiveBoard:
    def __init__(self, agents=AGENTS):
        self.agents = tuple(agents)
        self.lock = threading.RLock()
        self.episodes = []
        self.reset()

    def reset(self):
        """Start a new episode with an empty board."""
        with self.lock:
            self.board = Board(self.agents)
            self.tick = 0
            self.started = False
            self.read_log = {a: [] for a in self.agents}
            if getattr(self, "events", None) == [] and self.episodes:
                self.episodes.pop()  # a scheduler built without any turn
            self.events = []
            self.episodes.append(self.events)

    def next_cycle(self):
        """Called once at the start of every decision cycle."""
        with self.lock:
            if self.started:
                self.board.commit(self.tick)
                self.tick += 1
            self.started = True

    def can_read(self, agent):
        with self.lock:
            return (agent, self.tick) not in self.board.reads

    def view(self, agent):
        """Board text for this robot's prompt: posts it chose to read, then the unread count."""
        with self.lock:
            lines = []
            if self.read_log[agent]:
                lines.append("Board posts you have read:")
                lines += [f"- {p['sender']} (cycle {p['tick']}): {p['text']}" for p in self.read_log[agent]]
            n = self.board.unread(agent, self.tick)
            line = f"Board: {n} unread teammate post{'s' if n != 1 else ''}."
            if n and self.can_read(agent):
                line += " Call read_messages to read them. It is free and allowed once per cycle."
            lines.append(line)
            return "\n".join(lines)

    def offer_read(self, agent):
        """read_messages is offered only when there is something unread."""
        with self.lock:
            return self.can_read(agent) and self.board.unread(agent, self.tick) > 0

    def turn(self, agent, ask):
        """One robot's turn. ask(board_text, offer_read) returns the model reply."""
        reply = ask(self.view(agent), self.offer_read(agent))
        name, args = tool_call(reply)
        if name == "read_messages" and self.offer_read(agent):
            with self.lock:
                got = self.board.read(agent, self.tick)
                self.read_log[agent] += got
                self.events.append({"tick": self.tick, "agent": agent, "event": "read",
                                    "seqs": [p["seq"] for p in got]})
            reply = ask(self.view(agent), False)
            name, args = tool_call(reply)
        with self.lock:
            if name == "communicate":
                text = args.get("message", "")
                self.board.post(agent, text, self.tick, release=args.get("releases"))
                self.events.append({"tick": self.tick, "agent": agent, "event": "post",
                                    "text": text, "release": args.get("releases")})
            elif name != "read_messages":
                # A physical call, wait, observation or unparsable reply spends the slot.
                self.board.act(agent, self.tick)
                self.events.append({"tick": self.tick, "agent": agent, "event": "act", "tool": name})
        return reply


def ticking(scheduler_cls, live):
    """A RoboTalk scheduler whose cycle starts drive the board."""
    class TickingScheduler(scheduler_cls):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            live.reset()

        def ready_agents(self, *args, **kwargs):
            live.next_cycle()
            return super().ready_agents(*args, **kwargs)
    return TickingScheduler


def private_deliver(original):
    """Keep teammate messages off a robot's history: it reads them from the board."""
    def deliver(self, step, clock=None):
        if step.get("tool") == "communicate" and step.get("agent") != self.agent_id:
            return None
        return original(self, step, clock=clock) if clock is not None else original(self, step)
    return deliver
