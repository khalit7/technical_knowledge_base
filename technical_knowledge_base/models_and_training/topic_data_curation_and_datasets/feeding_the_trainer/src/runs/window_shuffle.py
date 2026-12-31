"""Lesson 19: buckets per batch if the WINDOWS of the sorted stream are shuffled (Megatron's definition) instead of the
documents. Joins the training documents in the sorted order, cuts 1,024-token windows, permutes the windows (seed 0),
takes 32 windows a step for 4,882 steps, counts distinct buckets of the tokens in each batch. Writes work/window_shuffle.json.
usage: nice -n 15 ~/kb_data/data/l19/venv/bin/python -B window_shuffle.py"""
import json, os, numpy as np
WORK = os.path.expanduser("~/kb_data/data/l19/work"); OUT = os.path.expanduser("~/kb_data/data/l19/w")
starts = np.fromfile(f"{OUT}/tok/fineweb.idx", dtype=np.int64); lens = np.diff(starts)
bucket_of = np.load(f"{WORK}/bucket_of.npy"); order = np.load(f"{WORK}/order_sorted.npy")
tok_bucket = np.repeat(bucket_of[order].astype(np.int8), lens[order])       # bucket of every token of the sorted stream
n_win = len(tok_bucket) // 1024; wb = tok_bucket[:n_win * 1024].reshape(n_win, 1024)
perm = np.random.default_rng(0).permutation(n_win)
nb = []
for s in range(4882):
    w = wb[perm[s * 32:(s + 1) * 32]]; nb.append(len(np.unique(w)))
res = dict(windows=int(n_win), buckets_per_batch=round(float(np.mean(nb)), 2), one_bucket=int(sum(1 for x in nb if x == 1)))
json.dump(res, open(f"{WORK}/window_shuffle.json", "w"), indent=1); print(res)
