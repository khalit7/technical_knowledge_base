"""Lesson 19: the spread inside the quality buckets and the shards (for the opening's caption and section 4).
Reads work/scores.npy (DCLM fastText score of every FineWeb row, prep.py), train_docs.npy, bucket_of.npy and prep.json.
Writes work/score_stats.json. usage: ~/kb_data/data/world/venv/bin/python -B score_stats.py"""
import json, os
import numpy as np
W = os.path.expanduser("~/kb_data/data/l19/work")
sc = np.load(f"{W}/scores.npy"); tr = np.load(f"{W}/train_docs.npy"); bk = np.load(f"{W}/bucket_of.npy"); prep = json.load(open(f"{W}/prep.json"))
s = sc[tr]; b = bk[tr]; out = {"buckets": []}
for k in range(10):
    x = s[b == k]; out["buckets"].append(dict(bucket=k, docs=int(len(x)), min=float(x.min()), max=float(x.max()), mean=float(x.mean()), median=float(np.median(x))))
out["share_above_0.2"] = float((s > 0.2).mean()); out["share_above_0.5"] = float((s > 0.5).mean())
out["shard_docs_min"] = int(min(prep["shard_docs"])); out["shard_docs_max"] = int(max(prep["shard_docs"])); out["shard_docs_mean"] = float(np.mean(prep["shard_docs"]))
json.dump(out, open(f"{W}/score_stats.json", "w"), indent=1)
print(json.dumps(out["buckets"][9]), out["buckets"][0]["max"], out["share_above_0.2"], out["shard_docs_min"], out["shard_docs_max"])
