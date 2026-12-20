"""Team return, shared advantage and policy-gradient loss (D010).

The formulas follow METHODOLOGY section 5. Plain Python, so they can be
tested on fixtures before any model is loaded.
"""
# D010 T008 W008

TOKEN_WEIGHT = 0.10
ACTION_WEIGHT = 0.10
PROGRESS_WEIGHT = 0.25
SLOT_KINDS = ("skill", "post", "wait")  # reads use tokens, not slots


def clip(x):
    return min(1.0, max(0.0, x))


def cost_fractions(tokens, token_budget, actions, horizon):
    """C_tokens and C_actions, each clipped to [0, 1].

    actions counts the team's calls by kind. Physical skills, posts and
    explicit waits use action slots; there are two per tick.
    """
    if token_budget <= 0 or horizon <= 0:  # D010 T026 W027
        raise ValueError("token budget and horizon must be positive")
    used = sum(actions.get(k, 0) for k in SLOT_KINDS)
    return clip(tokens / token_budget), clip(used / (2 * horizon))


def increments(progress):
    """P(t) - P(t - 1) for each tick after the first."""
    return [b - a for a, b in zip(progress, progress[1:])]


def team_return(success, c_tokens, c_actions, p_final, p_initial):
    """S x (1 - 0.10 C_tokens - 0.10 C_actions) + 0.25 (P(final) - P(initial))."""
    if not (0 <= p_initial <= 1 and 0 <= p_final <= 1):  # D010 T026 W027
        raise ValueError("progress is a fraction of milestones, between 0 and 1")
    s = 1.0 if success else 0.0
    cost = 1 - TOKEN_WEIGHT * clip(c_tokens) - ACTION_WEIGHT * clip(c_actions)
    return s * cost + PROGRESS_WEIGHT * (p_final - p_initial)


def advantages(returns, eps=1e-6):
    """One advantage per attempt, shared by both robots. None = skip the group."""
    n = len(returns)
    if n == 0:  # D010 T026 W027
        raise ValueError("a group needs at least one attempt")
    mean = sum(returns) / n
    std = (sum((r - mean) ** 2 for r in returns) / n) ** 0.5
    if std == 0:
        return None
    return [(r - mean) / (std + eps) for r in returns]


def policy_loss(adv, logp_a, logp_b):
    """L = -mean_g [A_g x (logp_A,g + logp_B,g)], A held constant."""
    if not (len(adv) == len(logp_a) == len(logp_b)):
        raise ValueError("one advantage and two log-probabilities per attempt")
    if not adv:  # D010 T026 W027
        raise ValueError("no attempts")
    return -sum(a * (x + y) for a, x, y in zip(adv, logp_a, logp_b)) / len(adv)
