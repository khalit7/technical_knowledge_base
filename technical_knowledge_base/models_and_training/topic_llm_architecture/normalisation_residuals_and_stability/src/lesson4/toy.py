"""toy.py: every number of lesson 4's toy (lesson 0's model of width 2) -> out/toy.json. Pure Python, no torch.
Rows: "the" (1, 0), "dog" (0, 2), "bone" (2, 0). Lesson 0: attention adds (1.575, 0.18), the feed-forward layer adds (1.198, 0)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
rows = {"the": (1.0, 0.0), "dog": (0.0, 2.0), "bone": (2.0, 0.0)}
def soft(z): m = max(z); e = [math.exp(v - m) for v in z]; s = sum(e); return [v / s for v in e]
def scores(x): return {w: x[0] * r[0] + x[1] * r[1] for w, r in rows.items()}
def probs(x): sc = scores(x); p = soft(list(sc.values())); return {w: round(v, 3) for w, v in zip(sc, p)}
def ffn(x):   # lesson 0's two units: (1, -1) and (-1, 1); writes (0.5, 0) and (0, 0.5)
    h1, h2 = max(0, x[0] - x[1]), max(0, x[1] - x[0]); return (0.5 * h1, 0.5 * h2)
add = lambda a, b: (a[0] + b[0], a[1] + b[1]); r = lambda v: [round(c, 4) for c in v]
x0 = rows["the"]; att = (1.575, 0.18); x1 = add(x0, att); f = ffn(x1); x2 = add(x1, f)
out = dict(start=r(x0), attn=r(att), after_attn=r(x1), ffn=r(f), after_ffn=r(x2), probs_add=probs(x2))
# replacing instead of adding: the layer's output IS the new vector
f_rep = ffn(att); out["replace"] = dict(after_attn=r(att), ffn=r(f_rep), after_ffn=r(f_rep), probs=probs(f_rep))
# a fresh layer that writes nothing (0, 0): adding keeps the vector, replacing wipes it
out["silent_layer"] = dict(add=r(add(x2, (0, 0))), add_probs=probs(x2), replace=[0, 0], replace_probs=probs((0.0, 0.0)))
# the slope through a stack: 12 sub-layers, each with slope 0.1 on its own (a small fresh layer)
out["slope"] = dict(per_layer=0.1, layers=12, replace=0.1 ** 12, add=round(1.1 ** 12, 3), add_6=round(1.1 ** 6, 3), replace_6=0.1 ** 6)
# norms on the finished vector (3.773, 0.18)
x = x2; L = math.hypot(*x); rms = L / math.sqrt(2); rn = (x[0] / rms, x[1] / rms)
mu = (x[0] + x[1]) / 2; c = (x[0] - mu, x[1] - mu); sd = math.sqrt((c[0] ** 2 + c[1] ** 2) / 2); ln = (c[0] / sd, c[1] / sd)
out["norm"] = dict(length=round(L, 3), rms=round(rms, 3), rmsnorm=r(rn), rmsnorm_length=round(math.hypot(*rn), 3), mean=round(mu, 4), centred=r(c), spread=round(sd, 4), layernorm=r(ln))
# the same stream twice as long reads the same after the norm
x2b = (2 * x[0], 2 * x[1]); rms2 = math.hypot(*x2b) / math.sqrt(2); out["norm"]["double"] = dict(raw=r(x2b), rmsnorm=r((x2b[0] / rms2, x2b[1] / rms2)))
# a second block reading the raw sum: unit 1's input grows with the stream
out["unit1_input"] = dict(block1=round(x1[0] - x1[1], 3), raw_after_block1=round(x2[0] - x2[1], 3), normed_after_block1=round(rn[0] - rn[1], 3))
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(out, indent=1))
