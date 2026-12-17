"""memorize.py: does robin-base do better on the text it has seen? (lesson 7, Deduplication and Contamination)

data_stats.py found that 15.1% of TinyStories training stories are exact copies of another training story (almost all
pairs) and that 30.0% of the validation stories also occur verbatim in train. This script measures what that does to
robin-base (one epoch: a story that occurs twice in train was trained on twice).

1. The held-out loss split by story (all of TinyStories validation, as common.heldout_loss cuts it: 257-token windows
   in order): the mean loss on tokens of validation stories that also occur in train ("val, also in train") and on the
   others ("val, clean"), against the canonical number over all of them.
2. Four groups of 300 stories of at least 96 tokens (numpy default_rng(4)):
     twice       training stories that occur twice or more in train
     once        training stories that occur exactly once
     val_in_train validation stories that also occur in train (so trained on once)
     val_clean   validation stories that do not occur in train (never trained on)
   For each: (a) the mean next-token loss on tokens 33 to 96 given everything before (teacher forcing, the story's own
   tokens, after <|endoftext|>); (b) greedy continuation of 64 tokens from <|endoftext|> plus its first 32 tokens: the
   share that reproduces the next 64 tokens exactly, and the mean number of leading tokens that match.
Writes runs/memorize.json. Run from src/: sh ../../src/world/gpu.sh l7 $P memorize.py   (about a minute)
"""
import hashlib, os, sys
from collections import Counter

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402

P, K, N, MINLEN = 32, 64, 300, 96


def bounds(a):
    z = np.flatnonzero(a == C.EOT)
    return list(zip(z + 1, np.append(z[1:], len(a))))


def hsh(a, s, e):
    return hashlib.blake2b(a[s:e].tobytes(), digest_size=8).digest()


@torch.no_grad()
def split_heldout(m, va, val_in):
    """Per-token loss over the validation windows, summed by whether the token's story is also in train."""
    n = (len(va) - 1) // C.CTX
    flag = np.zeros(len(va), dtype=bool)
    for (s, e), f in val_in:
        if f:
            flag[s - 1:e] = True   # the EOT before a story and the story itself (the EOT is predicted from the previous story's end)
    tot = {True: 0.0, False: 0.0}; cnt = {True: 0, False: 0}
    for b0 in range(0, n, 128):
        ix = range(b0, min(n, b0 + 128))
        xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = m(xy[:, :-1])[0]
        l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="none").view(len(ix), -1).cpu().numpy()
        fl = np.stack([flag[i * C.CTX + 1:i * C.CTX + C.CTX + 1] for i in ix])
        for f in (True, False):
            tot[f] += float(l[fl == f].sum()); cnt[f] += int((fl == f).sum())
    return {"val_also_in_train": round(tot[True] / cnt[True], 5), "val_clean": round(tot[False] / cnt[False], 5),
            "all": round((tot[True] + tot[False]) / (cnt[True] + cnt[False]), 5),
            "tokens_also_in_train": cnt[True], "tokens_clean": cnt[False]}


@torch.no_grad()
def tf_loss(m, arr, items):
    out = []
    for b0 in range(0, len(items), 100):
        rows = [np.concatenate([[C.EOT], arr[s:s + MINLEN]]) for s, e in items[b0:b0 + 100]]
        xy = torch.from_numpy(np.stack(rows).astype(np.int64)).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = m(xy[:, :-1])[0]
        l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="none").view(len(rows), -1)
        out.append(l[:, P:MINLEN].mean(1))   # targets are story tokens 33..96
    return float(torch.cat(out).mean())


def main():
    C.set_deterministic()
    tr, va = np.asarray(C.load_bin("train")), np.asarray(C.load_bin("val"))
    tb = [(s, e) for s, e in bounds(tr) if e > s]
    th = [hsh(tr, s, e) for s, e in tb]
    cnt = Counter(th)
    tset = set(th)
    vb = [(s, e) for s, e in bounds(va) if e > s]
    val_in = [((s, e), hsh(va, s, e) in tset) for s, e in vb]
    m = C.load("robin-base")
    out = {"about": "robin-base on text it has and has not seen. Written by src/memorize.py.", "prompt_tokens": P,
           "continued_tokens": K, "heldout_split": split_heldout(m, va, val_in), "groups": {}}
    print(out["heldout_split"], flush=True)
    rng = np.random.default_rng(4)
    seen, twice = set(), []
    for (s, e), x in zip(tb, th):
        if cnt[x] >= 2 and x not in seen and e - s >= MINLEN:
            seen.add(x); twice.append((s, e))
    once = [(s, e) for (s, e), x in zip(tb, th) if cnt[x] == 1 and e - s >= MINLEN]
    vin = [b for b, f in val_in if f and b[1] - b[0] >= MINLEN]
    vcl = [b for b, f in val_in if not f and b[1] - b[0] >= MINLEN]
    pick = lambda L: [L[i] for i in rng.choice(len(L), N, replace=False)]
    groups = {"twice": (tr, pick(twice)), "once": (tr, pick(once)), "val_in_train": (va, pick(vin)), "val_clean": (va, pick(vcl))}
    for g, (arr, items) in groups.items():
        prompts = [[C.EOT] + arr[s:s + P].tolist() for s, e in items]
        gens = C.sample(m, prompts, n_new=K, temperature=0, stop=(C.END,))
        exact, pref = 0, []
        for (s, e), gnr in zip(items, gens):
            truth = arr[s + P:s + P + K].tolist()
            n = 0
            for a_, b_ in zip(gnr, truth):
                if a_ != b_:
                    break
                n += 1
            pref.append(n); exact += int(n == K)
        out["groups"][g] = {"stories": len(items), "loss_tokens_33_96": round(tf_loss(m, arr, items), 4),
                            "exact_64": round(exact / len(items), 4), "mean_matching_tokens": round(float(np.mean(pref)), 2)}
        print(g, out["groups"][g], flush=True)
    out["pool_sizes"] = {"twice": len(twice), "once": len(once), "val_in_train": len(vin), "val_clean": len(vcl)}
    C.write_json(os.path.join(HERE, "runs", "memorize.json"), out)


if __name__ == "__main__":
    main()
