"""dims.py: how close to a right angle are random directions? 10,000 directions drawn at random in 896 numbers (the guest's stream)
and in 2 (the toy); the share of pairs whose angle is within 6 degrees of 90 (|cosine| < sin 6 = 0.105).  ->  out/dims.json"""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(0); R = {}
for n in (2, 896):
    X = rng.standard_normal((10000, n)); X /= np.linalg.norm(X, axis=1, keepdims=True)
    C = X[:2000] @ X[2000:4000].T
    R[str(n)] = dict(share_within_6deg=round(float((np.abs(C) < np.sin(np.radians(6))).mean()), 4), median_abs_cos=round(float(np.median(np.abs(C))), 4))
json.dump(R, open(os.path.join(H, "out/dims.json"), "w"), indent=1); print(R)
