"""Section 6's stepper on section 7's twelve documents: the first twelve documents sparrow reads with data seed 0,
lengths in sparrow's tokenizer ids including each document's EOT (data/l18.json "twelve", from twelve.py).
Megatron-LM's three GPTDataset indices, ported line for line from megatron/core/datasets/gpt_dataset.py (core_v0.21.0):
  document_index  _build_document_index: every document once per epoch, all epochs shuffled together
  sample_index    helpers.cpp build_sample_idx: (position in document_index, offset) where each sample starts
  shuffle_index   _build_shuffle_index: a permutation of the samples
with numpy.random.RandomState(1234) (Megatron's default --seed) consumed in the order of
_build_document_sample_shuffle_indices. The EOT is already in each length (Megatron's --append-eod adds the same).
For contrast, nanoGPT's get_batch: random start offsets with torch.randint, no index, no epochs.
  <world venv>/bin/python -B lesson/megatron_l18.py   (CPU, a second) -> data/meg_l18.json"""
import json, os
import numpy as np, torch
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lens = json.load(open(os.path.join(H, "data", "l18.json")))["twelve"]["lens"]
D = len(lens); SEQ = 1024; EPOCHS = 2; SEED = 1234; ADD = 1
sizes = np.array(lens, dtype=np.int32)
tokens_per_epoch = int(sizes.sum())
rs = np.random.RandomState(SEED)
document_index = np.mgrid[0:EPOCHS, 0:D][1].reshape(-1).astype(np.int32); rs.shuffle(document_index)

def build_sample_idx(sizes, document_idx, seq_length, num_epochs, tokens_per_epoch, add=1):
    num_samples = (num_epochs * tokens_per_epoch - add) // seq_length
    out = [[0, 0]]; di, off = 0, 0
    while len(out) <= num_samples:
        remaining = seq_length + add
        while remaining != 0:
            dlen = int(sizes[document_idx[di]]) - off
            remaining -= dlen
            if remaining <= 0:
                off += remaining + dlen - add; remaining = 0
            else:
                if di == len(document_idx) - 1:
                    off = int(sizes[document_idx[di]]) - add; break
                di += 1; off = 0
        out.append([di, off])
    return out
sample_index = build_sample_idx(sizes, document_index, SEQ, EPOCHS, tokens_per_epoch, ADD)
ns = len(sample_index) - 1
shuffle_index = np.arange(ns, dtype=np.uint32); rs.shuffle(shuffle_index)
pos = lambda e: int(sum(sizes[document_index[:e[0]]]) + e[1])
for k in range(ns): assert pos(sample_index[k + 1]) - pos(sample_index[k]) == SEQ
one = np.concatenate([np.full(s, d) for d, s in enumerate(sizes)]); n_one = len(one); per_epoch = (tokens_per_epoch - ADD) // SEQ
g = torch.Generator().manual_seed(SEED); starts = torch.randint(n_one - SEQ, (per_epoch,), generator=g).tolist()
cov = np.zeros(n_one, dtype=int)
for s in starts: cov[s:s + SEQ] += 1
rng = np.random.default_rng(0); n_big, L = 50_000_000, 2048; k = n_big // L
cnt = np.zeros(n_big + 1, dtype=np.int32); st = rng.integers(0, n_big - L, k); np.add.at(cnt, st, 1); np.add.at(cnt, st + L, -1)
c = np.cumsum(cnt)[:n_big]
def docs_of(smp):
    a, b = sample_index[smp], sample_index[smp + 1]
    return [int(document_index[p]) for p in range(a[0], b[0] + 1)]
res = {"D": D, "seq": SEQ, "epochs": EPOCHS, "seed": SEED, "sizes": sizes.tolist(), "document_index": document_index.tolist(),
       "sample_index": sample_index, "shuffle_index": shuffle_index.tolist(), "num_samples": ns,
       "tail": EPOCHS * tokens_per_epoch - pos(sample_index[ns]) - ADD,
       "first_reads": [{"stream_sample": int(shuffle_index[j]), "docs": docs_of(int(shuffle_index[j]))} for j in range(ns)],
       "nanogpt": {"starts": starts, "tokens": n_one, "samples": per_epoch, "unseen_frac": float((cov == 0).mean()),
                   "twice_or_more_frac": float((cov >= 2).mean())},
       "nanogpt_big": {"tokens": n_big, "L": L, "samples": int(k), "unseen_frac": float((c == 0).mean()), "exp_minus_1": float(np.exp(-1))}}
json.dump(res, open(os.path.join(H, "data", "meg_l18.json"), "w"), indent=1)
print(ns, res["tail"], res["first_reads"][:3], res["nanogpt"]["unseen_frac"], res["nanogpt"]["twice_or_more_frac"], per_epoch)
