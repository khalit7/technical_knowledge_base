"""first_hole.py (review round 4): where sentinel 0 sits in training. T5's rule (train_wren.random_spans) on 100,000 draws of
256 tokens: the length of the first kept run (the place of the first hole). CPU, seconds.  -> out/first_hole.json"""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as W
rng = np.random.default_rng(0); first = np.array([int(np.argmax(W.random_spans(W.T, rng))) for _ in range(100000)])
out = dict(mean=float(first.mean()), share_64_or_more=float((first >= 64).mean()))
json.dump(out, open(os.path.join(H, "out/first_hole.json"), "w"), indent=1); print(out)
