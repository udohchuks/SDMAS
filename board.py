"""Public message board for the leaderless SDMAS mode (D006).

Posts are public and commit at the tick boundary, so nobody reads a post
in the tick it was written. Each robot sees an unread count, may read once
per tick, and has its own cursor. Reading never advances the world. A post
may carry a structured release key that wakes a waiting partner next tick
without revealing the text.
"""
# D006 T004 W004


class BoardError(ValueError):
    """A board call the protocol does not allow."""


class Board:
    def __init__(self, agents):
        self.agents = list(agents)
        self.reset()

    def reset(self):
        """Clear everything between episodes."""
        self.posts = []
        self.pending = []
        self.cursors = {a: 0 for a in self.agents}
        self.slots = set()
        self.reads = set()
        self.tick = 0

    def _check(self, agent, tick):
        if agent not in self.cursors:
            raise BoardError(f"unknown agent {agent}")
        if tick < self.tick:
            raise BoardError(f"tick {tick} is already committed (board at {self.tick})")

    def _use_slot(self, agent, tick):
        if (agent, tick) in self.slots:
            raise BoardError(f"{agent} already used its action slot in tick {tick}")
        self.slots.add((agent, tick))

    def act(self, agent, tick):
        """Record that the robot spent its slot on a physical skill or wait."""
        self._check(agent, tick)
        self._use_slot(agent, tick)

    def post(self, agent, text, tick, release=None):
        """Queue a public post. It uses the robot's action slot."""
        self._check(agent, tick)
        self._use_slot(agent, tick)
        self.pending.append({"sender": agent, "tick": tick, "text": str(text),
                             "release": release})

    def commit(self, tick):
        """Close the tick: publish its posts in a fixed order, not arrival order."""
        if tick < self.tick:
            raise BoardError(f"tick {tick} is already committed")
        due = [p for p in self.pending if p["tick"] <= tick]
        self.pending = [p for p in self.pending if p["tick"] > tick]
        due.sort(key=lambda p: (p["tick"], self.agents.index(p["sender"])))
        for p in due:
            self.posts.append(dict(p, seq=len(self.posts)))
        self.tick = tick + 1

    def _visible(self, agent, tick):
        return [p for p in self.posts[self.cursors[agent]:]
                if p["sender"] != agent and p["tick"] < tick]

    def unread(self, agent, tick):
        """How many teammate posts the robot has not read. Shown every tick."""
        self._check(agent, tick)
        return len(self._visible(agent, tick))

    def read(self, agent, tick):
        """Return unseen teammate posts in order. Once per tick; no world step."""
        self._check(agent, tick)
        if (agent, tick) in self.reads:
            raise BoardError(f"{agent} already read in tick {tick}")
        self.reads.add((agent, tick))
        got = self._visible(agent, tick)
        if got:
            self.cursors[agent] = got[-1]["seq"] + 1
        return [dict(p) for p in got]

    def releases_for(self, agent, tick):
        """Release keys committed by teammates in the previous tick, without text."""
        self._check(agent, tick)
        return [(p["sender"], p["release"]) for p in self.posts
                if p["release"] and p["sender"] != agent and p["tick"] == tick - 1]
