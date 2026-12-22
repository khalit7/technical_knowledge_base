"""Section 5: the main provider breaks every reply off after 20 tokens. When should the breaker count a call as good? The world's
own Breaker on a simulated clock, 10 messages a second for 20 s, 20 seeds; first token and token times as the model stub's.
Writes ../runs/l13_cut_sim.json. A simulation, not a run of the app. python3 -B l13_cut_sim.py"""
import heapq
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../src/world/app/v3"))
from chatapp import resilience as R  # noqa: E402

NOW = [0.0]


class Clock:
    monotonic = staticmethod(lambda: NOW[0])


R.time = Clock
FIRST, CUT = 0.0351, 0.0351 + 19 * 0.00973


def run(rule, seed):
    rng, t, events, k = random.Random(seed), 100.0, [], 0
    b, cut, n = R.Breaker("sim"), 0, 0
    while True:
        t += rng.expovariate(10)
        if t > 120:
            break
        heapq.heappush(events, (t, k, "send"))
        k += 1
    while events:
        NOW[0], i, what = heapq.heappop(events)
        if what == "send":
            n += 1
            if b.allow():                                         # else: the second provider, a whole reply
                heapq.heappush(events, (NOW[0] + FIRST, i, "first"))
                heapq.heappush(events, (NOW[0] + CUT, i, "cut"))
        elif what == "first" and rule != "judged at the end":
            b.success()
        elif what == "cut":
            cut += 1
            if rule != "as built":
                b.failure()
    return cut / n


out = {r: [round(run(r, s), 4) for s in range(20)] for r in ("as built", "a cut counts as a failure too", "judged at the end")}
for r, v in out.items():
    print(r, "cut replies: median", statistics.median(v), "range", min(v), max(v))
json.dump({"seconds": 20, "rate": 10, "cut_share": out}, open(os.path.join(HERE, "../runs/l13_cut_sim.json"), "w"), indent=1)
