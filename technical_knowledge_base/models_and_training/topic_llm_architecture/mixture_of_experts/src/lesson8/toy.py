"""toy.py: every toy number of lesson 8. The toy is lesson 0's (width 2; words dog (0, 2), bone (2, 0), the (1, 0)), with the vectors
attention left in "dog bone the" (lesson 3's toy.py): dog (0, 4), bone (3.964, 0.036), the (2.575, 0.18).
Lesson 3's feed-forward layer had two hidden units; here the layer is four experts of one hidden unit each (key, value, ReLU), the first two
being lesson 3's units, and a router with one row per expert. Top 2 of 4; weights = softmax over all four, renormalised over the two chosen
(the same as a softmax over the two chosen scores). Also: the balancing loss on a small batch, by hand. -> out/toy.json"""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
X = {"dog": (0.0, 4.0), "bone": (3.964, 0.036), "the": (2.575, 0.18)}
KEY = [(1, -1), (-1, 1), (1, 0), (0, 1)]
VAL = [(0.5, 0), (0, 0.5), (0, 0.5), (0.5, 0)]
ROUT = [(1, -1), (-1, 1), (0.5, 0), (0, 0.5)]
dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
r3 = lambda v: round(v, 3)
out = {"experts": [dict(key=k, value=v, router=r) for k, v, r in zip(KEY, VAL, ROUT)], "tokens": {}}
for w, x in X.items():
    s = [dot(r, x) for r in ROUT]
    z = sum(math.exp(v) for v in s); p = [math.exp(v) / z for v in s]
    top = sorted(range(4), key=lambda i: -s[i])[:2]
    g = [p[i] / sum(p[j] for j in top) for i in top]
    eo = {i: tuple(max(0.0, dot(KEY[i], x)) * c for c in VAL[i]) for i in range(4)}
    y = tuple(sum(gi * eo[i][c] for gi, i in zip(g, top)) for c in range(2))
    dense = tuple(sum(eo[i][c] for i in range(4)) for c in range(2))
    out["tokens"][w] = dict(x=x, scores=[r3(v) for v in s], probs=[r3(v) for v in p], top=[i + 1 for i in top], gates=[r3(v) for v in g],
                            unit=[r3(max(0.0, dot(KEY[i], x))) for i in range(4)], expert_out={i + 1: [r3(c) for c in eo[i]] for i in range(4)},
                            out=[r3(c) for c in y], dense_out=[r3(c) for c in dense])
# the balancing loss by hand: 4 experts, top 1, a batch of 4 tokens. f_i share of tokens sent to i, P_i mean router probability.
def aux(fs, ps): return len(fs) * sum(f * p for f, p in zip(fs, ps))
out["aux"] = dict(collapsed=dict(f=[1, 0, 0, 0], P=[0.7, 0.1, 0.1, 0.1], loss=r3(aux([1, 0, 0, 0], [0.7, 0.1, 0.1, 0.1]))),
                  balanced=dict(f=[0.25] * 4, P=[0.25] * 4, loss=r3(aux([0.25] * 4, [0.25] * 4))))
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(out["tokens"], indent=0)); print(out["aux"])
