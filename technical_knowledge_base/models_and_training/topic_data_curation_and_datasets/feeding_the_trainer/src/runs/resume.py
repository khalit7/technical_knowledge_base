"""Lesson 19: stop a loader after k samples, save the state it offers, restart in a fresh loader, and compare with an
uninterrupted run: the next 1,000 sample ids position by position, and over the whole epoch which ids were read twice
and which never.

The data: 4,000 samples with ids 0..3999 in 8 shards of 500 (shard s holds ids 500 s .. 500 s + 499), standing in for
the windows of 8 token shards. k = 640 (20 batches of 32), as on the old page.
Loaders:
  index           Megatron style: shuffle_index = numpy RandomState(seed).permutation(n); the state is one integer,
                  the samples consumed; resume reads shuffle_index[consumed:]
  restart_same    the naive restart: start the epoch again with the same seed (no state saved)
  restart_new     the naive restart with a new seed
  hf_plain        Hugging Face datasets IterableDataset over the 8 shards, no shuffle; state_dict() / load_state_dict()
  hf_shuffle      the same with .shuffle(seed=0, buffer_size=1000) (datasets 5.2.0 default: buffer fed from up to 10 shards)
  hf_shuffle_1    the same with max_buffer_input_shards=1 (one shard at a time; in 5.2.0 still the half-flush buffer)
  sdl_map         torchdata StatefulDataLoader, map-style dataset, RandomSampler with a seeded generator, 2 workers
  sdl_hf_plain    StatefulDataLoader over hf_plain, 2 workers
  sdl_hf_shuffle  StatefulDataLoader over hf_shuffle, 2 workers
  sdl_hf_shuffle_1 StatefulDataLoader over hf_shuffle_1, 2 workers
  sdl_hf_shuffle_w0, _w1, _w4   StatefulDataLoader over hf_shuffle with 0, 1 and 4 workers
  dl_hf_shuffle   plain torch DataLoader over hf_shuffle, 2 workers, resumed by skipping k samples of a fresh loader
Writes work/resume.json and work/resume_seqs.json (the id lists of index, restart_same and hf_shuffle). usage: nice -n 15 ~/kb_data/data/l19/venv/bin/python -B resume.py"""
import json, os, sys, time
import numpy as np, torch
from torch.utils.data import DataLoader, Dataset, RandomSampler
import datasets
from datasets import IterableDataset
import torchdata
from torchdata.stateful_dataloader import StatefulDataLoader

torch.set_num_threads(1)
WORK = os.path.expanduser("~/kb_data/data/l19/work")
N, S, K, NEXT, BS = 4000, 8, 640, 1000, 32
SH = N // S


def gen(shard_ids):
    for s in shard_ids:
        for i in range(s * SH, (s + 1) * SH): yield {"id": i}


def hf(shuffle=None):
    ds = IterableDataset.from_generator(gen, gen_kwargs={"shard_ids": list(range(S))})
    if shuffle == "default": ds = ds.shuffle(seed=0, buffer_size=1000)
    if shuffle == "one": ds = ds.shuffle(seed=0, buffer_size=1000, max_buffer_input_shards=1)
    return ds


class MapDS(Dataset):
    def __len__(self): return N
    def __getitem__(self, i): return {"id": i}


def flat(batches): return [int(x) for b in batches for x in b["id"]]


SEQ = {}


def compare(full, first, rest, name=None):
    """full: uninterrupted epoch; first: ids read before the stop; rest: ids read after the restart (to the end).
    For a named loader the three lists are kept for the page's figure (work/resume_seqs.json)."""
    if name: SEQ[name] = dict(full=list(map(int, full)), first=list(map(int, first)), rest=list(map(int, rest)))
    nxt_full, nxt_res = full[K:K + NEXT], rest[:NEXT]
    same = sum(a == b for a, b in zip(nxt_full, nxt_res))
    seen = first + rest
    cnt = np.bincount(np.array(seen), minlength=N)
    return dict(next_same_position=int(same), next_same_set=int(len(set(nxt_full) & set(nxt_res))),
                epoch_read=len(seen), read_twice=int((cnt == 2).sum() + 2 * (cnt > 2).sum()), never_read=int((cnt == 0).sum()),
                exact=bool(seen == full))


def run_loader(make, n_before):
    """Read n_before samples from a fresh loader, return (ids, loader, iterator)."""
    dl = make(); it = iter(dl); got = []
    while len(got) < n_before: got += flat([next(it)])
    return got, dl, it


def main():
    res = {}; t0 = time.time()
    # ---- index (Megatron style)
    shuffle_index = np.random.RandomState(1234).permutation(N)
    full = shuffle_index.tolist(); consumed = K
    first, rest = full[:K], shuffle_index[consumed:].tolist()
    res["index"] = compare(full, first, rest, "index") | dict(state="consumed_samples = %d" % consumed)
    # ---- naive restarts
    res["restart_same"] = compare(full, first, full, "restart_same") | dict(state="none (epoch restarted, same seed)")
    other = np.random.RandomState(99).permutation(N).tolist()
    res["restart_new"] = compare(full, first, other[:N - K]) | dict(state="none (epoch restarted, new seed; reads the remaining count)")
    # ---- Hugging Face datasets alone
    for name, sh in (("hf_plain", None), ("hf_shuffle", "default"), ("hf_shuffle_1", "one")):
        full = [r["id"] for r in hf(sh)]
        ds = hf(sh); it = iter(ds); first = [next(it)["id"] for _ in range(K)]
        state = ds.state_dict()
        ds2 = hf(sh); ds2.load_state_dict(state); rest = [r["id"] for r in ds2]
        res[name] = compare(full, first, rest, name if name == "hf_shuffle" else None) | dict(state=json.dumps(state)[:400])
    # ---- torchdata StatefulDataLoader (2 workers) and a plain DataLoader
    def sdl_map():
        g = torch.Generator(); g.manual_seed(0)
        return StatefulDataLoader(MapDS(), batch_size=BS, sampler=RandomSampler(MapDS(), generator=g), num_workers=2)
    makers = {"sdl_map": sdl_map,
              "sdl_hf_plain": lambda: StatefulDataLoader(hf(None), batch_size=BS, num_workers=2),
              "sdl_hf_shuffle": lambda: StatefulDataLoader(hf("default"), batch_size=BS, num_workers=2)}
    makers["sdl_hf_shuffle_1"] = lambda: StatefulDataLoader(hf("one"), batch_size=BS, num_workers=2)
    for nw in (0, 1, 4):                         # the default shuffle with other worker counts
        makers[f"sdl_hf_shuffle_w{nw}"] = (lambda nw: lambda: StatefulDataLoader(hf("default"), batch_size=BS, num_workers=nw))(nw)
    for name, make in makers.items():
        full = flat(make())
        first, dl, it = run_loader(make, K)
        state = dl.state_dict(); del it, dl
        dl2 = make(); dl2.load_state_dict(state)
        try:
            rest = flat(dl2)
        except Exception as e:                      # recorded, not hidden: the page reports it
            res[name] = dict(error=type(e).__name__ + ": " + str(e).strip().splitlines()[-1][:300], state_keys=sorted(state.keys())); continue
        res[name] = compare(full, first, rest) | dict(state_keys=sorted(state.keys()))
    # plain DataLoader: no state; the usual workaround is to skip k samples of a fresh loader
    make = lambda: DataLoader(hf("default"), batch_size=BS, num_workers=2)
    full = flat(make()); first = full[:K]; rest = flat(make())[K:]
    res["dl_hf_shuffle"] = compare(full, first, rest) | dict(state="none (fresh loader, first k samples skipped)")
    res["_meta"] = dict(N=N, shards=S, k=K, next=NEXT, batch=BS, torch=torch.__version__, torchdata=torchdata.__version__,
                        datasets=datasets.__version__, numpy=np.__version__, python=sys.version.split()[0], seconds=round(time.time() - t0))
    json.dump(res, open(f"{WORK}/resume.json", "w"), indent=1)
    json.dump(SEQ, open(f"{WORK}/resume_seqs.json", "w"))
    for k, v in res.items():
        if k != "_meta": print(k, {x: v.get(x) for x in ("next_same_position", "next_same_set", "read_twice", "never_read", "exact", "error")})
    print(res["_meta"])


if __name__ == "__main__":
    main()
