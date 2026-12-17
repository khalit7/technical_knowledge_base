"""perstory.py: robin-base's loss story by story, one measure for sections 1, 2 and 7 of lesson 7.

Every story is scored the same way: <|endoftext|> then the story's own tokens (its first 256 if longer), robin-base's
next-token loss on every story token, given everything before it in the story. Group losses are token-weighted means;
the standard error is the spread of per-story means over the square root of the number of stories (a guide, not exact).

Groups (story texts found by hashing token ids, as data_stats.py does):
  twice        training texts that occur twice in train (first copy), 3,000 sampled (numpy default_rng(4))
  once         training texts that occur once, 3,000 sampled
  val_in_train every validation story that also occurs in train (trained on once)
  val_clean    every validation story with no copy in train (never trained on)
  val_all      the whole validation split, story by story
Quality scores (section 1): the val_clean stories' per-story mean loss, as a CCNet-style score from a model that never
read them: percentiles, the highest and lowest 1% (share with a non-ASCII character, mean length) and openings of the
5 highest and 5 lowest.
Writes runs/perstory.json. Run from src/ under the bench lock (about a minute).
"""
import hashlib, os, sys
from collections import Counter

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402

NS = 3000


def bounds(a):
    z = np.flatnonzero(a == C.EOT)
    return [(s + 1, e) for s, e in zip(z, np.append(z[1:], len(a))) if e > s + 1]


def hsh(a, s, e):
    return hashlib.blake2b(a[s - 1:e].tobytes(), digest_size=8).digest()   # the EOT before the story plus the story


@torch.no_grad()
def score(m, arr, items):
    """Per-story (sum of losses, number of tokens)."""
    sums, cnts = np.zeros(len(items)), np.zeros(len(items))
    order = np.argsort([min(e - s, C.CTX) for s, e in items])
    for b0 in range(0, len(items), 256):
        ii = order[b0:b0 + 256]
        rows = [np.concatenate([[C.EOT], arr[items[i][0]:min(items[i][1], items[i][0] + C.CTX)]]) for i in ii]
        L = max(len(r) for r in rows)
        x = np.zeros((len(rows), L), dtype=np.int64); msk = np.zeros((len(rows), L - 1), dtype=bool)
        for k, r in enumerate(rows):
            x[k, :len(r)] = r; msk[k, :len(r) - 1] = True
        xt = torch.from_numpy(x).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = m(xt[:, :-1])[0]
        l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), xt[:, 1:].reshape(-1), reduction="none").view(len(rows), -1).cpu().numpy()
        for k, i in enumerate(ii):
            sums[i] = l[k][msk[k]].sum(); cnts[i] = msk[k].sum()
    return sums, cnts


def summary(sums, cnts):
    per = sums / cnts
    return {"stories": int(len(per)), "tokens": int(cnts.sum()), "loss": round(float(sums.sum() / cnts.sum()), 4),
            "se": round(float(per.std(ddof=1) / np.sqrt(len(per))), 4)}


def main():
    C.set_deterministic()
    tr, va = np.asarray(C.load_bin("train")), np.asarray(C.load_bin("val"))
    tb = bounds(tr); th = [hsh(tr, s, e) for s, e in tb]
    cnt = Counter(th); tset = set(th)
    seen, twice = set(), []
    for b, x in zip(tb, th):
        if cnt[x] == 2 and x not in seen:
            seen.add(x); twice.append(b)
    once = [b for b, x in zip(tb, th) if cnt[x] == 1]
    vb = bounds(va); vflag = [hsh(va, s, e) in tset for s, e in vb]
    vin = [b for b, f in zip(vb, vflag) if f]; vcl = [b for b, f in zip(vb, vflag) if not f]
    rng = np.random.default_rng(4)
    pick = lambda L: [L[i] for i in rng.choice(len(L), NS, replace=False)]
    m = C.load("robin-base"); m.eval()
    out = {"about": "robin-base story by story (EOT + story, first 256 tokens). Written by src/perstory.py.", "groups": {}}
    res = {}
    for g, arr, items in (("twice", tr, pick(twice)), ("once", tr, pick(once)), ("val_in_train", va, vin), ("val_clean", va, vcl)):
        res[g] = score(m, arr, items) + (items,)
        out["groups"][g] = summary(*res[g][:2]); print(g, out["groups"][g], flush=True)
    s_all = np.concatenate([res["val_in_train"][0], res["val_clean"][0]]); c_all = np.concatenate([res["val_in_train"][1], res["val_clean"][1]])
    out["groups"]["val_all"] = summary(s_all, c_all)
    # quality scores on stories robin-base never read
    sums, cnts, items = res["val_clean"]; sc = sums / cnts
    texts = [C.decode(va[s:e].tolist()) for s, e in items]
    srt = np.argsort(sc); n1 = len(sc) // 100
    nonascii = lambda idx: round(float(np.mean([any(ord(c) > 127 for c in texts[i]) for i in idx])), 4)
    meanlen = lambda idx: round(float(np.mean([items[i][1] - items[i][0] for i in idx])), 1)
    words = lambda i: " ".join(texts[i].split()[:16])
    out["quality_val_clean"] = {"stories": len(sc), "percentiles": {str(p): round(float(np.percentile(sc, p)), 4) for p in (1, 10, 50, 90, 99, 99.9)},
                                "top1pct": {"non_ascii_share": nonascii(srt[-n1:]), "mean_tokens": meanlen(srt[-n1:])},
                                "bottom1pct": {"non_ascii_share": nonascii(srt[:n1]), "mean_tokens": meanlen(srt[:n1])},
                                "all": {"non_ascii_share": nonascii(range(len(sc))), "mean_tokens": meanlen(range(len(sc)))},
                                "highest": [{"loss": round(float(sc[i]), 3), "start": words(i)} for i in srt[::-1][:12]],
                                "lowest": [{"loss": round(float(sc[i]), 3), "start": words(i)} for i in srt[:5]]}
    print(out["quality_val_clean"], flush=True)
    C.write_json(os.path.join(HERE, "runs", "perstory.json"), out)


if __name__ == "__main__":
    main()
