"""probe_unseen.py (review round 3): why the own-token probe tops out near 98% before the first block. Share of the 25,600
scored tokens (texts 400 to 499 of probe.py's 500) whose token never occurs in the 400 fitting texts: a probe cannot learn a
class it never saw.  python probe_unseen.py -> out/probe_unseen.json"""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as W
C, T = W.C, W.T
va = C.load_bin("val"); x = np.stack([va[i * T:i * T + T].astype(np.int64) for i in range(500)])
seen = set(x[:400].ravel().tolist()); te = x[400:].ravel()
out = {"unseen_share": float(np.mean([t not in seen for t in te])), "scored": int(te.size)}
json.dump(out, open(os.path.join(H, "out/probe/../probe_unseen.json"), "w"), indent=1); print(out)
