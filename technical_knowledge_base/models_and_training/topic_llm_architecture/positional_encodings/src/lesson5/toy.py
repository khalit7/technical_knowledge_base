"""toy.py: every number of lesson 5 worked by hand on lesson 0's toy (rows "dog" (0, 2), "bone" (2, 0), "the" (1, 0)) and lesson 2's head
(query table (2, 0), key table (1, -1), value table (1, 0)). Writes out/toy.json. Plain Python, no torch."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
ROW = {"dog": (0., 2.), "bone": (2., 0.), "the": (1., 0.)}
WQ, WK, WV = (2., 0.), (1., -1.), (1., 0.)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
add = lambda a, b: tuple(x + y for x, y in zip(a, b))
def softmax(s):
    m = max(x for x in s if x != -math.inf); e = [math.exp(x - m) if x != -math.inf else 0. for x in s]; z = sum(e); return [x / z for x in e]
def head(rows, mask=True, bias=None):
    """lesson 2's head on a list of 2-number rows; returns every token's scores, weights and what it brings back"""
    q = [dot(r, WQ) for r in rows]; k = [dot(r, WK) for r in rows]; v = [dot(r, WV) for r in rows]; out = []
    for i in range(len(rows)):
        s = [q[i] * k[j] if (j <= i or not mask) else -math.inf for j in range(len(rows))]
        if bias: s = [x - bias * (i - j) if x != -math.inf else x for j, x in enumerate(s)]
        w = softmax(s); out.append(dict(q=q[i], scores=s, w=w, back=sum(a * b for a, b in zip(w, v))))
    return dict(k=k, v=v, tok=out)
R = lambda x: round(x, 4)
J = {}
# 1. order: swap dog and bone, no positions, with and without the mask
for name, order in dict(dbt=["dog", "bone", "the"], bdt=["bone", "dog", "the"]).items():
    for mask in (False, True):
        h = head([ROW[w] for w in order], mask)
        J[f"{name}_{'mask' if mask else 'nomask'}"] = dict(order=order, back=[R(t["back"]) for t in h["tok"]], w=[[R(x) for x in t["w"]] for t in h["tok"]])
# the counting head: equal weights over everything before (query 0), the start token's value 1 and every other value 0 -> 1/t
J["count"] = [R(1 / t) for t in range(1, 9)]
# 2. learned place rows added to the input: place 1 (1, 0), places 2 and 3 (0, 0)
P = [(1., 0.), (0., 0.), (0., 0.)]
for name, order in dict(dbt=["dog", "bone", "the"], bdt=["bone", "dog", "the"]).items():
    rows = [add(ROW[w], P[i]) for i, w in enumerate(order)]; h = head(rows)
    J[f"learned_{name}"] = dict(rows=rows, k=h["k"], v=h["v"], scores=[R(x) for x in h["tok"][2]["scores"]], w=[R(x) for x in h["tok"][2]["w"]], back=R(h["tok"][2]["back"]))
# sinusoidal place rows of width 2, one speed: (sin p, cos p), p = 1, 2, 3, ...
J["sin_rows"] = [[R(math.sin(p)), R(math.cos(p))] for p in range(1, 8)]
J["sin_wrap"] = R(2 * math.pi)
# 3. RoPE on pairs: rotate a 2-number vector by angle p * theta
rot = lambda v, a: (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))
th = 0.5
q0, k0 = ROW["the"], ROW["bone"]           # this head's query and key tables are the identity: q = row of "the", k = row of "bone"
rope = {}
for m, n in [(3, 2), (10, 9), (3, 1), (103, 102)]:
    q, k = rot(q0, m * th), rot(k0, n * th); rope[f"{m}_{n}"] = dict(q=[R(x) for x in q], k=[R(x) for x in k], score=R(dot(q, k)), angle_q=m * th, angle_k=n * th)
rope["plain"] = dot(q0, k0); rope["cos_half"] = R(2 * math.cos(0.5)); rope["cos_one"] = R(2 * math.cos(1.0))
J["rope"] = rope
# frequencies of a head of 64 numbers (32 pairs), base 10,000 and 1,000,000: angle per token and turns
def freqs(base, d=64): return [base ** (-2 * i / d) for i in range(d // 2)]
for b in (10000, 1000000):
    f = freqs(b)
    J[f"freq_{b}"] = dict(fast=R(f[0]), second=R(f[1]), slow=f[-1], wavelength_fast=R(2 * math.pi / f[0]), wavelength_slow=round(2 * math.pi / f[-1]),
                         turn_256=sum(1 for x in f if x * 256 >= 2 * math.pi), slow_deg_1000=R(math.degrees(f[-1] * 1000)), slow_deg_32768=R(math.degrees(f[-1] * 32768)))
# wren's RoPE: head width 32 (16 pairs), base 10,000
f = freqs(10000, 32); J["wren_rope"] = dict(pairs=16, turn_256=sum(1 for x in f if x * 256 >= 2 * math.pi), slow_deg_256=R(math.degrees(f[-1] * 256)), wavelength_slow=round(2 * math.pi / f[-1]))
# 4. ALiBi: lesson 2's head, slope 1, both orders
for name, order in dict(dbt=["dog", "bone", "the"], bdt=["bone", "dog", "the"]).items():
    h = head([ROW[w] for w in order], True, bias=1.0); t = h["tok"][2]
    J[f"alibi_{name}"] = dict(scores=[R(x) for x in t["scores"]], w=[R(x) for x in t["w"]], back=R(t["back"]))
J["alibi_slopes8"] = [2 ** (-(i + 1)) for i in range(8)]
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(J, open(os.path.join(H, "out/toy.json"), "w"), indent=1)
print(json.dumps(J, indent=0)[:4000])
