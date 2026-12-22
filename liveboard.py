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

from board import Board, BoardError

AGENTS = ("agent_0", "agent_1")
_POST_KEYS = frozenset({"to", "message", "releases", "coordination_phase"})


def _valid_post(args):
    """Return normalized message text when a communicate call matches RoboTalk's arg rules."""
    msg = args.get("message")
    if not isinstance(msg, str) or not set(args) <= _POST_KEYS:
        return None
    normalized = " ".join(msg.strip().split())
    return normalized or None


# D006 T031 W032: shown only together with READ_TOOL.
READ_HINT = " Call read_messages to read them. It is free and allowed once per cycle."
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
    def __init__(self, agents=AGENTS, defer_posts=False):
        self.agents = tuple(agents)
        self.defer_posts = defer_posts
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
            self._staged = {}
            if getattr(self, "events", None) == [] and self.episodes:
                self.episodes.pop()  # a scheduler built without any turn
            self.events = []
            self.episodes.append(self.events)

    def _reject_locked(self, agent):
        staged = self._staged.pop(agent, None)
        if staged is None:
            return
        staged["event"].clear()
        staged["event"].update({"tick": staged["tick"], "agent": agent,
                                "event": "act", "tool": "communicate"})
        self.board.act(agent, staged["tick"])

    def confirm(self, agent):
        """Publish a staged post after RoboTalk accepts it (D006 T027)."""
        with self.lock:
            staged = self._staged.pop(agent, None)
            if staged is None:
                return
            self.board.post(agent, staged["text"], staged["tick"], release=staged["release"])

    def reject(self, agent):
        """Discard a staged post after RoboTalk rejects it (D006 T027)."""
        with self.lock:
            self._reject_locked(agent)

    def next_cycle(self):
        """Called once at the start of every decision cycle."""
        with self.lock:
            if self.started:
                for agent in list(self._staged):
                    self._reject_locked(agent)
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
                line += READ_HINT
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
            # D006 T027: only valid posts publish; unoffered/repeat read_messages
            # and invalid communicate calls spend the slot and log an act event.
            text = _valid_post(args) if name == "communicate" else None
            if text is not None:
                event = {"tick": self.tick, "agent": agent, "event": "post",
                         "text": text, "release": args.get("releases")}
                if self.defer_posts:
                    if agent in self._staged or (agent, self.tick) in self.board.slots:
                        raise BoardError(f"{agent} already used its action slot in tick {self.tick}")
                    self._staged[agent] = {"tick": self.tick, "text": text,
                                           "release": args.get("releases"), "event": event}
                else:
                    self.board.post(agent, text, self.tick, release=args.get("releases"))
                self.events.append(event)
            else:
                # Physical call, wait, observation, bad post, unoffered/repeat read, or unparsable reply.
                if agent in self._staged:
                    raise BoardError(f"{agent} already used its action slot in tick {self.tick}")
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


def private_deliver(original, live=None):
    """Keep teammate messages off a robot's history; confirm or reject staged posts (D006 T027)."""
    def deliver(self, step, clock=None):
        if step.get("tool") == "communicate":
            if step.get("agent") != self.agent_id:
                return None
            if live is not None:
                if step.get("error"):
                    live.reject(self.agent_id)
                else:
                    live.confirm(self.agent_id)
        return original(self, step, clock=clock) if clock is not None else original(self, step)
    return deliver
