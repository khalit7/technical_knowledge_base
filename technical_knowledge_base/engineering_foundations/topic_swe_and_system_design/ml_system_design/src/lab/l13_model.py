"""The features, the rule, the model and the bill of a decision (sections 1 to 4), in plain Python and scikit-learn."""
import re

import numpy as np
from sklearn.linear_model import LogisticRegression

LOOK, MISS = 2.0, 10.0            # assumptions, in dollars: a human's look; a missed conversation
THRESHOLD = LOOK / MISS           # flag when chance x MISS > LOOK
NAMES = ["user_msgs", "says_still", "asks_person", "charge"]
W = [re.compile(r"\b(still|again)\b", re.I), re.compile(r"\b(person|human)\b", re.I), re.compile(r"\bcharged\b", re.I)]


def features(c, whole=False, all_rows=False):
    """The four features at the moment of the decision. whole: also read what came after it (section 4's mistake).
    all_rows: count the replies too (section 2's mistake)."""
    m = c["msgs"] if whole else c["msgs"][: c["at"] + 2]      # up to the pause: the last user message and its reply
    u = [t for r, t in m if r == "user"]
    return [len(m) if all_rows else len(u), int(bool(W[0].search(u[-1]))),
            int(any(W[1].search(t) for t in u)), int(any(W[2].search(t) for t in u))]


def table(cs, **k):
    return np.array([features(c, **k) for c in cs], float), np.array([c["needs"] for c in cs])


def fit(X, y, weight=None):
    return LogisticRegression(max_iter=1000).fit(X, y, sample_weight=weight)


def bill(flag, y):
    """What a set of decisions costs, per 1,000 conversations, with its parts."""
    n = len(y)
    flag, y = np.asarray(flag, bool), np.asarray(y, bool)
    return {"n": n, "needed": int(y.sum()), "flagged": int(flag.sum()), "right": int((flag & y).sum()),
            "false": int((flag & ~y).sum()), "missed": int((~flag & y).sum()),
            "cost_per_1000": round(float(LOOK * flag.sum() + MISS * (~flag & y).sum()) / n * 1000, 1)}
