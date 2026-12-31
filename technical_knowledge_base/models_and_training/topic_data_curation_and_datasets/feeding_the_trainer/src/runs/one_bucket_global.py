"""Lesson 19: why the global permutation still has one-bucket batches. For each step of order_global, the number of
documents in the batch and whether it holds one bucket. Writes work/one_bucket_global.json.
usage: nice -n 15 ~/kb_data/data/l19/venv/bin/python -B one_bucket_global.py"""
import json, os, numpy as np
WORK = os.path.expanduser("~/kb_data/data/l19/work"); OUT = os.path.expanduser("~/kb_data/data/l19/w")
starts = np.fromfile(f"{OUT}/tok/fineweb.idx", dtype=np.int64); lens = np.diff(starts)
bucket_of = np.load(f"{WORK}/bucket_of.npy"); order = np.load(f"{WORK}/order_global.npy")
STEP = 32 * 1024; c = np.cumsum(lens[order]); c0 = c - lens[order]
nd, one = [], []
for s in range(4882):
    a, b = s * STEP, (s + 1) * STEP + 1
    i, j = int(np.searchsorted(c, a, side="right")), int(np.searchsorted(c0, b, side="left"))
    nd.append(j - i); one.append(len(set(bucket_of[order[i:j]].tolist())) == 1)
nd = np.array(nd); one = np.array(one)
res = dict(one_bucket=int(one.sum()), docs_in_one_bucket_batches=sorted(nd[one].tolist()),
           max_docs_in_one_bucket_batch=int(nd[one].max()), median_docs_all=float(np.median(nd)))
json.dump(res, open(f"{WORK}/one_bucket_global.json", "w"), indent=1); print(res)
