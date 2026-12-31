"""Lesson 19: the two buffer shuffles side by side on the same 80 shards (prep.py), with the real library each time.
  classic  datasets 5.0.0 (BufferShuffledExamplesIterable.__iter__: a full buffer hands out a random slot and puts the
           next example read into it; the same loop as 4.8.5 and WebDataset's shuffle)
  half     datasets 5.2.0 (iterable_dataset.py lines 2053 to 2079: fill to buffer_size, permute, yield all but
           buffer_size // 2, keep the rest; changed in 5.1.0, the docstring still describes the classic loop)
Both with .shuffle(seed, buffer_size=1000, max_buffer_input_shards=1 or 10) via orders.hf_order, seeds 0 and 1.
Run once per environment; each run adds its datasets version's rows to work/buffers.json.
usage: nice -n 15 ~/kb_data/data/l19/venv500/bin/python -B buffers.py   (5.0.0)
       nice -n 15 ~/kb_data/data/l19/venv/bin/python -B buffers.py      (5.2.0)"""
import json, os
import numpy as np, datasets
import orders as O
P = os.path.join(O.WORK, "buffers.json")
res = json.load(open(P)) if os.path.exists(P) else {}
v = datasets.__version__
for k in (1, 10):
    for seed in (0, 1):
        o = O.hf_order(seed, 1000, k); nb, ns, tv = O.per_batch(o)
        row = dict(datasets=v, max_buffer_input_shards=k, seed=seed, buckets_per_batch=round(float(nb.mean()), 2),
                   one_bucket_batches=int((nb == 1).sum()), shards_per_batch=round(float(ns.mean()), 2), tv=round(float(tv.mean()), 2))
        if k == 1 and seed == 0 and v.startswith("5.2"):
            row["equals_order_buf1k"] = bool(np.array_equal(o, np.load(os.path.join(O.WORK, "order_buf1k.npy"))))
        res[f"{v}_k{k}_s{seed}"] = row; print(row)
json.dump(res, open(P, "w"), indent=1)
