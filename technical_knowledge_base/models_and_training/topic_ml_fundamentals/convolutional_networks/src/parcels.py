"""src/world/photos.py again, with two additions for this lesson: the tear can be kept to one half of the parcel, and the shades can differ (the envelopes of a second shop; make_envelopes gives the style "between", compute.py has all three)."""
import numpy as np


def marked(n, seed, half=None, card=.65, table=.25, dark=.10, noise=.10):
    r = np.random.default_rng([29, seed]); torn = r.integers(0, 2, n); P = np.full((n, 16, 16), table)
    for i in range(n):
        h, w = r.integers(9, 11, 2); C = np.full((h, w), card); k = np.arange(4)
        def line(dy, dx, lo=0, hi=None): y = r.integers(0, h - 3 * abs(dy)); x = r.integers(lo, hi or w - 3 * dx); C[y + (3 if dy < 0 else 0) + dy * k, x + dx * k] = dark
        for _ in range(2): line(*((0, 1), (1, 0))[r.integers(2)])
        if torn[i]: line((1, -1)[r.integers(2)], 1, *{None: (0, None), 'left': (0, 2), 'right': (w - 5, w - 3)}[half])
        else: line(*((0, 1), (1, 0))[r.integers(2)])
        P[i, 3:3 + h, 3:3 + w] = C
    return np.clip(P + r.normal(0, noise, P.shape), 0, 1), torn


def make_envelopes(n, seed=0):
    return marked(n, seed, card=.90, table=.60, dark=.55, noise=.08)
