"""Lesson 19: the read orders of the 80 quality-sorted shards (prep.py), and how mixed each training batch is.

Orders (lists of FineWeb document indices, every training document once):
  sorted   (a) the shards in the order they were written (bucket 0's eight shards, then bucket 1's, ...), no shuffle
  buf1k    (b) Hugging Face datasets: IterableDataset over the 80 shards, .shuffle(seed=0, buffer_size=1000,
               max_buffer_input_shards=1): shard order shuffled, then one 1,000-document buffer fed from one shard at a
               time. In datasets 5.2.0 the buffer is the half-flush one (fill to 1,000, permute, yield 500, keep 500;
               since 5.1.0), not the classic replace-a-random-slot buffer of WebDataset and datasets up to 5.0.0, whose
               docstring 5.2.0 still repeats; buffers.py measures both side by side
  buf1k_rr     the same with datasets 5.2's default max_buffer_input_shards=10 (the buffer is fed round robin from 10
               shards at a time); measured here only, not trained
  shardonly    shard order shuffled, no buffer (seed 0); measured here only
  global   (c) one global permutation: the world's fineweb_s0 order (rng(0).permutation of all rows, restricted to the
               documents it reads), so arm (c) is the world's run fineweb_s0
A training batch is what sparrow reads in one step: 32 x 1,024 consecutive tokens of the stream (documents joined, as
the world's tokens.stream does). Per batch we count the quality buckets and the shards whose tokens it holds, and the
total variation distance of its bucket mix (by tokens) from the true mix (1/10 each).
Writes work/order_<name>.npy and work/orders.json. usage: nice -n 15 ~/kb_data/data/l19/venv/bin/python -B orders.py"""
import json, os, time
import numpy as np

WORK = os.path.expanduser("~/kb_data/data/l19/work"); OUT = os.path.expanduser("~/kb_data/data/l19/w")
starts = np.fromfile(f"{OUT}/tok/fineweb.idx", dtype=np.int64); lens = np.diff(starts)
shards = json.load(open(f"{WORK}/shards.json")); bucket_of = np.load(f"{WORK}/bucket_of.npy")
train = np.load(f"{WORK}/train_docs.npy")
B = 4882 * 32 * 1024 + 1; STEP = 32 * 1024; NB = 10
shard_of = np.full(len(lens), -1, np.int16)
for s in shards: shard_of[s["docs"]] = s["shard"]


def hf_order(seed, buffer_size, max_shards):
    from datasets import IterableDataset
    def gen(shard_ids):
        for i in shard_ids:
            for d in shards[i]["docs"]: yield {"doc": d}
    ds = IterableDataset.from_generator(gen, gen_kwargs={"shard_ids": list(range(len(shards)))})
    assert ds.num_shards == len(shards), ds.num_shards
    if buffer_size:
        ds = ds.shuffle(seed=seed, buffer_size=buffer_size, max_buffer_input_shards=max_shards)
    return np.array([r["doc"] for r in ds], dtype=np.int64)


def per_batch(order):
    """For each training step: distinct buckets, distinct shards, and the TV distance of the bucket mix by tokens."""
    c = np.cumsum(lens[order]); c0 = c - lens[order]
    steps = 4882; nb, ns, tv = [], [], []
    for s in range(steps):
        a, b = s * STEP, (s + 1) * STEP + 1                # tokens [a, b) of the stream
        i, j = int(np.searchsorted(c, a, side="right")), int(np.searchsorted(c0, b, side="left"))
        docs = order[i:j]
        tok = np.minimum(c[i:j], b) - np.maximum(c0[i:j], a)
        bk = bucket_of[docs]; mix = np.bincount(bk, weights=tok, minlength=NB) / tok.sum()
        nb.append(len(set(bk.tolist()))); ns.append(len(set(shard_of[docs].tolist()))); tv.append(0.5 * np.abs(mix - 1 / NB).sum())
    return np.array(nb), np.array(ns), np.array(tv)


def main():
    t0 = time.time(); orders = {}
    orders["sorted"] = np.array([d for s in shards for d in s["docs"]], dtype=np.int64)
    rng = np.random.default_rng(0); orders["shardonly"] = np.array([d for i in rng.permutation(len(shards)) for d in shards[i]["docs"]])
    orders["buf1k"] = hf_order(0, 1000, 1)
    orders["buf1k_rr"] = hf_order(0, 1000, 10)
    tset = set(train.tolist()); orders["global"] = train.copy()        # fineweb_s0's order
    res = {}
    for k, o in orders.items():
        assert len(o) == len(train) and set(o.tolist()) == tset, k
        np.save(f"{WORK}/order_{k}.npy", o)
        nb, ns, tv = per_batch(o)
        # where the bucket changes in the stream (sorted order): the step at which each bucket's first token is read
        c0 = np.cumsum(lens[o]) - lens[o]; first = {}
        for b in range(NB):
            idx = np.nonzero(bucket_of[o] == b)[0]; first[b] = int(c0[idx[0]] // STEP)
        res[k] = dict(buckets_per_batch=round(float(nb.mean()), 2), shards_per_batch=round(float(ns.mean()), 2),
                      tv_mean=round(float(tv.mean()), 3), one_bucket_batches=int((nb == 1).sum()),
                      buckets_per_batch_hist=np.bincount(nb, minlength=NB + 1).tolist(),
                      first_step_of_bucket=first, first_400=[int(bucket_of[d]) for d in o[:400]],
                      bucket_at_step=[int(bucket_of[o[int(np.searchsorted(np.cumsum(lens[o]), s * STEP, side='right'))]]) for s in range(0, 4882, 61)])
        print(k, {x: res[k][x] for x in ("buckets_per_batch", "shards_per_batch", "tv_mean", "one_bucket_batches")}, flush=True)
    res["_meta"] = dict(steps=4882, step_tokens=STEP, docs=int(len(train)), shards=len(shards), buckets=NB, seconds=round(time.time() - t0),
                        datasets=__import__("datasets").__version__, numpy=np.__version__)
    json.dump(res, open(f"{WORK}/orders.json", "w"), indent=1)


if __name__ == "__main__":
    main()
