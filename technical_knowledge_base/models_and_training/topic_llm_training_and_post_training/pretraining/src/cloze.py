"""cloze.py: a small multiple-choice benchmark for a base model, scored by likelihood (lesson 7, Base-model evaluation).

The items: 1,000 TinyStories validation stories (random.Random(5) sample of those with at least 4 sentences and a last
sentence of 4 to 40 words). The question is the story without its last sentence; the four options are its true last
sentence and the last sentences of three other sampled stories. The model is not asked to write anything: each option
is scored by the log-probability the model gives its tokens after the question, and the highest wins. Two scorings,
as base-model benchmarks report them: the sum of the option's token log-probabilities ("acc_sum"), and the mean per
token ("acc_mean", length-normalised). Chance is 25%. The question is cut from the left so question + option fits 256.
Validation stories are never trained on, so the benchmark is clean by construction (data_stats.py checks how many
validation stories also occur verbatim in train).
"""
import os, random, re, sys

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402

_SENT = re.compile(r"(?:(?<=[.!?])|(?<=[.!?]\"))\s+")
_items = None


def items(n=1000, seed=5):
    global _items
    if _items is not None:
        return _items
    va = np.asarray(C.load_bin("val"))
    z = np.flatnonzero(va == C.EOT)
    bounds = list(zip(z + 1, np.append(z[1:], len(va))))
    rng = random.Random(seed)
    order = list(range(len(bounds))); rng.shuffle(order)
    picked = []
    for i in order:
        s, e = bounds[i]
        text = C.decode(va[s:e].tolist()).strip()
        sents = _SENT.split(text)
        if len(sents) < 4 or not (4 <= len(sents[-1].split()) <= 40):
            continue
        picked.append((" ".join(sents[:-1]), sents[-1], int(i)))
        if len(picked) == n:
            break
    out = []
    for k, (q, end, vi) in enumerate(picked):
        others = [picked[(k + d) % n][1] for d in (n // 4, n // 2, 3 * n // 4)]
        opts = [end] + others
        perm = list(range(4)); random.Random(1000 + k).shuffle(perm)
        out.append({"q": q, "options": [opts[p] for p in perm], "answer": perm.index(0), "val_story": vi})
    _items = out
    return out


@torch.no_grad()
def score(model, its, batch=256, per_item=False):
    model.eval()
    dev = next(model.parameters()).device
    rows = []   # (item, option, ids, n_option_tokens)
    for k, it in enumerate(its):
        q = [C.EOT] + C.encode(it["q"])
        for j, o in enumerate(it["options"]):
            oi = C.encode(" " + o)
            room = C.CTX + 1 - len(oi)
            ids = ([C.EOT] + q[-(room - 1):]) if len(q) > room else q
            rows.append((k, j, ids + oi, len(oi)))
    tot = np.zeros((len(its), 4)); mean = np.zeros((len(its), 4))
    rows.sort(key=lambda r: len(r[2]))
    for b0 in range(0, len(rows), batch):
        rb = rows[b0:b0 + batch]
        L = max(len(r[2]) for r in rb)
        x = torch.zeros(len(rb), L, dtype=torch.long)
        for i, r in enumerate(rb):
            x[i, :len(r[2])] = torch.tensor(r[2])
        x = x.to(dev)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = model(x[:, :-1])[0].float()
        lp = F.log_softmax(logits, -1).gather(-1, x[:, 1:, None])[..., 0]
        for i, r in enumerate(rb):
            n, m = len(r[2]), r[3]
            s = lp[i, n - 1 - m:n - 1].sum().item()
            tot[r[0], r[1]] = s; mean[r[0], r[1]] = s / m
    ans = np.array([it["answer"] for it in its])
    model.train()
    if per_item:
        return {"sum": (tot.argmax(1) == ans).tolist(), "mean": (mean.argmax(1) == ans).tolist()}
    return {"acc_sum": round(float((tot.argmax(1) == ans).mean()), 4), "acc_mean": round(float((mean.argmax(1) == ans).mean()), 4),
            "n": len(its)}
