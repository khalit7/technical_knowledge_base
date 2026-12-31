"""Lesson 19: the resume test of resume.py, hf_shuffle and hf_shuffle_1 only, run under an older datasets whose buffer
is the classic one (replace a random slot; datasets 4.8.5 and 5.0.0, iterable_dataset.py BufferShuffledExamplesIterable).
Same data (4,000 ids in 8 shards of 500), same k = 640, same buffer (1,000, seed 0) as resume.py.
Writes work/resume_classic_<datasets version>.json. usage: nice -n 15 ~/kb_data/data/l19/venv500/bin/python -B resume_classic.py"""
import json, os, sys
import numpy as np
import datasets
from datasets import IterableDataset
WORK = os.path.expanduser("~/kb_data/data/l19/work")
N, S, K, NEXT = 4000, 8, 640, 1000
SH = N // S
def gen(shard_ids):
    for s in shard_ids:
        for i in range(s * SH, (s + 1) * SH): yield {"id": i}
def hf(shuffle):
    ds = IterableDataset.from_generator(gen, gen_kwargs={"shard_ids": list(range(S))})
    if shuffle == "default": ds = ds.shuffle(seed=0, buffer_size=1000)
    if shuffle == "one": ds = ds.shuffle(seed=0, buffer_size=1000, max_buffer_input_shards=1)
    return ds
def compare(full, first, rest):
    nxt_full, nxt_res = full[K:K + NEXT], rest[:NEXT]
    seen = first + rest; cnt = np.bincount(np.array(seen), minlength=N)
    return dict(next_same_position=int(sum(a == b for a, b in zip(nxt_full, nxt_res))), epoch_read=len(seen),
                read_twice=int((cnt == 2).sum() + 2 * (cnt > 2).sum()), never_read=int((cnt == 0).sum()), exact=bool(seen == full))
res = {"datasets": datasets.__version__}
for name, sh in (("hf_shuffle", "default"), ("hf_shuffle_1", "one")):
    try:
        full = [r["id"] for r in hf(sh)]
        ds = hf(sh); it = iter(ds); first = [next(it)["id"] for _ in range(K)]
        state = ds.state_dict(); ds2 = hf(sh); ds2.load_state_dict(state); rest = [r["id"] for r in ds2]
        res[name] = compare(full, first, rest) | dict(state=json.dumps(state)[:400])
    except Exception as e: res[name] = dict(error=f"{type(e).__name__}: {str(e)[:200]}")
json.dump(res, open(f"{WORK}/resume_classic_{datasets.__version__}.json", "w"), indent=1)
print(json.dumps(res, indent=1)[:1500])
