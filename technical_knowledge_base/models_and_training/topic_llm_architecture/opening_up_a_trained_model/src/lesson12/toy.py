"""toy.py: activation patching on lesson 0's toy (rows: the (1, 0), dog (0, 2), bone (2, 0); one block: plain attention, then the
feed-forward layer of two units, keys (1, -1), (-1, 1), values (0.5, 0), (0, 0.5), ReLU). Clean: "dog bone the"; corrupted: "dog dog the".
Patch one vector of the clean run into the corrupted run: a token's row (before the block) or its vector after attention.
Metric: the last token's logit difference bone minus dog, and P(bone).  ->  out/toy.json"""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROW = {"the": np.array([1., 0]), "dog": np.array([0., 2]), "bone": np.array([2., 0])}
WORDS = ["the", "dog", "bone"]


def run(words, patch=None):
    X = np.array([ROW[w] for w in words]); src = None
    if patch and patch[0] == "row": X[patch[1]] = patch[2]
    A = []
    for t in range(len(X)):
        s = X[:t + 1] @ X[t]; w = np.exp(s - s.max()); w /= w.sum(); A.append(X[t] + w @ X[:t + 1])
    A = np.array(A)
    if patch and patch[0] == "attn": A[patch[1]] = patch[2]
    x = A[-1]; h = np.maximum(0, np.array([x[0] - x[1], x[1] - x[0]])); out = x + h[0] * np.array([.5, 0]) + h[1] * np.array([0, .5])
    lg = np.array([out @ ROW[w] for w in WORDS]); p = np.exp(lg - lg.max()); p /= p.sum()
    return dict(rows=X.tolist(), after_attn=A.tolist(), final=out.tolist(), logits=dict(zip(WORDS, lg.round(3).tolist())), p=dict(zip(WORDS, p.round(3).tolist())), ld=round(float(lg[2] - lg[1]), 3))


clean = run(["dog", "bone", "the"]); corr = run(["dog", "dog", "the"])
grid = {}
for kind in ("row", "attn"):
    for t in range(3):
        src = np.array(clean["rows"][t] if kind == "row" else clean["after_attn"][t]); r = run(["dog", "dog", "the"], (kind, t, src))
        grid[f"{kind}_{t}"] = dict(ld=r["ld"], p_bone=r["p"]["bone"], share=round((r["ld"] - corr["ld"]) / (clean["ld"] - corr["ld"]), 3))
out = dict(clean=clean, corrupt=corr, grid=grid)
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1)
print(json.dumps(dict(clean=[clean["ld"], clean["p"]], corrupt=[corr["after_attn"][2], corr["final"], corr["logits"], corr["ld"], corr["p"]], grid=grid), indent=0))
