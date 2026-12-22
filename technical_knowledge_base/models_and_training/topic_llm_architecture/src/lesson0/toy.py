"""toy.py: the two-number model that lesson 0 runs by hand, sections 1 to 5 -> out/toy.json. Invented, not trained; no positions, no
normalisation, attention without its learned tables. python3 toy.py"""
import json, math, os
V = {"the": (1, 0), "dog": (0, 2), "bone": (2, 0)}; S = ["dog", "bone", "the"]
relu = lambda x: max(0.0, x); r = lambda v, n=3: [round(x, n) for x in v]
def soft(z): e = [math.exp(x) for x in z]; return [x / sum(e) for x in e]
x = V["the"]; dots = [x[0] * V[t][0] + x[1] * V[t][1] for t in S]; w = soft(dots)
avg = [sum(a * V[t][i] for a, t in zip(w, S)) for i in (0, 1)]
after = [x[i] + avg[i] for i in (0, 1)]
h = [relu(after[0] - after[1]), relu(after[1] - after[0])]; add = [.5 * h[0], .5 * h[1]]
end = [after[i] + add[i] for i in (0, 1)]
sc = {t: end[0] * v[0] + end[1] * v[1] for t, v in V.items()}; p = dict(zip(sc, soft(list(sc.values()))))
sc0 = {t: after[0] * v[0] + after[1] * v[1] for t, v in V.items()}; p0 = dict(zip(sc0, soft(list(sc0.values()))))
o = dict(vocab=V, sentence=S, dots=dots, weights=r(w), average=r(avg), after_attention=r(after), hidden=r(h), ffn_adds=r(add), end=r(end),
         scores={k: round(v, 2) for k, v in sc.items()}, p={k: round(v, 3) for k, v in p.items()}, p_without_ffn={k: round(v, 3) for k, v in p0.items()})
json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/toy.json"), "w"), indent=1); print(json.dumps(o, indent=1))
