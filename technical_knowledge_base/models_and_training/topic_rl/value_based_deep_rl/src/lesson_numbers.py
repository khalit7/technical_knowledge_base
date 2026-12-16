"""Lesson 4's small exact numbers (no training): the w, 2w pair of section 3 with each leg of the deadly triad removed.
Run: python3 lesson_numbers.py  (writes lesson_numbers.json, read by make_data.py; checked by check_lesson.mjs)

The pair (Sutton and Barto, section 11.2): two states share one weight w; the first is worth w (feature 1), the second 2w
(feature 2). The first moves to the second with reward 0; the second moves to the end with reward 0. All true values are 0.
"""
import json, os

A, W0, K = 0.1, 10.0, 10


def off_policy(gamma=1.0, k=K):
    # only the first state's move is ever updated (the data never shows the second state's own move): off-policy
    w = W0; ws = [w]
    for _ in range(k):
        w = w + A * (0 + gamma * 2 * w - w) * 1
        ws.append(w)
    return ws


def on_policy(gamma=1.0, k=K):
    # both moves are updated in turn, as often as a walk makes them: first -> second, then second -> end
    w = W0; ws = [w]
    for i in range(k):
        if i % 2 == 0:
            w = w + A * (0 + gamma * 2 * w - w) * 1      # first state: target 0 + gamma * 2w, feature 1
        else:
            w = w + A * (0 + 0 - 2 * w) * 2              # second state: the end is worth 0, feature 2
        ws.append(w)
    return ws


def monte_carlo(k=K):
    # no bootstrapping: the label is the return actually received from the first state, 0
    w = W0; ws = [w]
    for _ in range(k):
        w = w + A * (0 - w) * 1
        ws.append(w)
    return ws


def table(gamma=1.0, k=K):
    # no function approximation: two separate numbers, V1 and V2 (start 10 and 20, as w and 2w did); only V1 is updated
    v1, v2 = W0, 2 * W0; out = [[v1, v2]]
    for _ in range(k):
        v1 = v1 + A * (0 + gamma * v2 - v1)
        out.append([v1, v2])
    return out


def e_max_normals(m, n=200000, lo=-10.0, hi=10.0):
    # expected maximum of m independent standard normal errors: integral of x * m * phi(x) * Phi(x)^(m-1) (midpoint rule)
    import math
    h = (hi - lo) / n; tot = 0.0
    for i in range(n):
        x = lo + (i + 0.5) * h
        tot += x * m * math.exp(-x * x / 2) / math.sqrt(2 * math.pi) * (0.5 * (1 + math.erf(x / math.sqrt(2)))) ** (m - 1) * h
    return tot


r6 = lambda xs: [round(x, 6) for x in xs]
res = {'alpha': A, 'w0': W0,
       'off_policy': r6(off_policy()), 'factor': 1 + A * (2 * 1.0 - 1),
       'on_policy': r6(on_policy()), 'factor_second': 1 - 4 * A,
       'monte_carlo': r6(monte_carlo()),
       'table': [r6(p) for p in table()],
       'check_gamma_04': r6(off_policy(0.4, 2)),
       # section 7: four moves with the same true value and independent errors of standard deviation 1: the max is
       # on average this far above the truth (Double's estimate, picked by one set of errors and scored by another, 0)
       'e_max': {str(m): round(e_max_normals(m), 4) + 0.0 for m in range(1, 11)}}
if __name__ == '__main__':
    for k, v in res.items():
        print(k, v)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lesson_numbers.json'), 'w'), indent=1)
