"""stream_size.py: how big magpie's stream is at each reading (TinyStories validation positions, seeds 0 to 2): the mean
vector norm, and the ratio of the largest coordinate's mean absolute value to the median coordinate's. Supports the
"why the final LayerNorm" aside. Writes src/l4/out/stream_size.json."""
import os, json, numpy as np
from lens_lib import *
out = {}
for s in range(3):
    X = load_reads(s, 7539)["ts"][:, 1:].reshape(-1, 7, 384).astype(np.float32)
    nrm = np.linalg.norm(X, axis=-1).mean(0); ma = np.abs(X).mean(0)
    out[str(s)] = dict(norm=[round(float(x), 2) for x in nrm], top_over_median=[round(float(m.max() / np.median(m)), 1) for m in ma])
    print(s, out[str(s)])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "stream_size.json"), "w"))
