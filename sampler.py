"""Mastery estimates and the 80/20 adaptive sampler (D009).

Mastery comes from fresh first attempts. A milestone whose prerequisite
never held in an episode is not counted for that episode. Each draw picks
one stored unit: 80% of draws choose a milestone in proportion to 1 - p and
then a unit that shows it; 20% choose any unit uniformly. A unit is drawn
once per draw, then one of its eligible views is chosen.
"""
# D009 T007 W007
import random


class BootstrapError(RuntimeError):
    """No verified examples exist: stop and report."""


def mastery(episodes, previous=None):
    """Smoothed per-milestone mastery p = (s + 1) / (n + 2).

    Each episode maps milestone -> True (verified first-attempt success),
    False (eligible but missed) or None (prerequisite never held).
    With no eligible episode the previous estimate, or 0.5, is kept.
    """
    previous = previous or {}
    names = sorted({m for e in episodes for m in e} | set(previous))
    out = {}
    for m in names:
        seen = [e[m] for e in episodes if e.get(m) is not None]
        n, s = len(seen), sum(1 for v in seen if v)
        out[m] = (s + 1) / (n + 2) if n else previous.get(m, 0.5)
    return out


class Sampler:
    def __init__(self, units, p, seed, adaptive_share=0.8):
        if not units:
            raise BootstrapError("no verified examples in the buffer")
        self.units = list(units)
        self.rng = random.Random(seed)
        self.share = adaptive_share
        self.by_milestone = {}
        for u in self.units:
            for m in u["milestones"]:
                self.by_milestone.setdefault(m, []).append(u)
        self.p = {m: p.get(m, 0.5) for m in self.by_milestone}
        self.log = []

    def draw(self):
        weights = {m: 1 - v for m, v in self.p.items() if 1 - v > 0}
        if weights and self.rng.random() < self.share:
            names = sorted(weights)
            milestone = self.rng.choices(names, [weights[m] for m in names])[0]
            unit = self.rng.choice(self.by_milestone[milestone])
            path = "adaptive"
        else:
            milestone, unit, path = None, self.rng.choice(self.units), "uniform"
        view = self.rng.choice(unit["views"])
        entry = {"path": path, "milestone": milestone, "unit": unit["id"], "view": view}
        self.log.append(entry)
        return entry
