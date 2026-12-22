"""toy.py: every number of lesson 3's toy (lesson 0's model of width 2) -> out/toy.json. CPU, instant.
Rows: "the" (1, 0), "dog" (0, 2), "bone" (2, 0); sentence "dog bone the"; attention as in lesson 0 (a plain weighted average, scores by dot
product with the token's own row). The feed-forward layer of lesson 0: keys (rows of A) (1, -1) and (-1, 1); values (columns of B) (0.5, 0) and (0, 0.5)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
rows = {"dog": (0.0, 2.0), "bone": (2.0, 0.0), "the": (1.0, 0.0)}; sent = ["dog", "bone", "the"]
keys = [(1.0, -1.0), (-1.0, 1.0)]; vals = [(0.5, 0.0), (0.0, 0.5)]
dot = lambda a, b: sum(x * y for x, y in zip(a, b)); add = lambda a, b: tuple(x + y for x, y in zip(a, b)); mul = lambda s, a: tuple(s * x for x in a)
r = lambda v, n=4: [round(x, n) for x in v] if isinstance(v, (tuple, list)) else round(v, n)
out = {"tokens": {}}
for i, w in enumerate(sent):
    x = rows[w]; sc = [dot(x, rows[sent[j]]) for j in range(i + 1)]; e = [math.exp(s) for s in sc]; wt = [v / sum(e) for v in e]
    att = (0.0, 0.0)
    for j in range(i + 1): att = add(att, mul(wt[j], rows[sent[j]]))
    s = add(x, att)                                    # the stream before the feed-forward layer
    pre = [dot(k, s) for k in keys]; h = [max(0.0, p) for p in pre]
    f = (0.0, 0.0)
    for hi, v in zip(h, vals): f = add(f, mul(hi, v))
    lin = (0.0, 0.0)                                   # the same two matrices without the cut
    for p, v in zip(pre, vals): lin = add(lin, mul(p, v))
    end = add(s, f); score = {u: dot(end, rows[u]) for u in rows}
    out["tokens"][w] = dict(weights=r(wt, 3), attn=r(att, 3), stream=r(s, 3), pre=r(pre, 3), h=r(h, 3), ffn=r(f, 4), linear=r(lin, 4), end=r(end, 4),
                            scores={u: r(v, 3) for u, v in score.items()})
# what each unit's value pushes: its value scored against the three rows
out["value_scores"] = [{u: dot(v, rows[u]) for u in rows} for v in vals]
# the two matrices without the cut are one matrix: B A
A = keys; B = [[vals[0][0], vals[1][0]], [vals[0][1], vals[1][1]]]
out["BA"] = [[sum(B[i][k] * A[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
# the gated layer by hand on "the": gate rows = the keys, up rows (1, 0) and (0, 1), the same values; SiLU(z) = z * sigmoid(z)
silu = lambda z: z / (1 + math.exp(-z)); s = tuple(out["tokens"]["the"]["stream"]); up = [(1.0, 0.0), (0.0, 1.0)]
g = [dot(k, s) for k in keys]; u = [dot(q, s) for q in up]; hg = [silu(a) * b for a, b in zip(g, u)]; fg = (0.0, 0.0)
for hi, v in zip(hg, vals): fg = add(fg, mul(hi, v))
out["gated_the"] = dict(gate=r(g, 3), silu=r([silu(a) for a in g], 3), up=r(u, 3), h=r(hg, 3), out=r(fg, 3))
# the curves at a few points (for the text; the curves themselves are owned by Activation functions)
gelu = lambda z: 0.5 * z * (1 + math.tanh(math.sqrt(2 / math.pi) * (z + 0.044715 * z ** 3)))
out["curves"] = {str(z): dict(relu=max(0, z), gelu=round(gelu(z), 4), silu=round(silu(z), 4)) for z in (-3, -1, -0.5, 0, 0.5, 1, 2.395, 3)}
out["curves_min"] = dict(gelu=round(min(gelu(z / 1000) for z in range(-4000, 1)), 4), silu=round(min(silu(z / 1000) for z in range(-6000, 1)), 4))
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(out, indent=0))
