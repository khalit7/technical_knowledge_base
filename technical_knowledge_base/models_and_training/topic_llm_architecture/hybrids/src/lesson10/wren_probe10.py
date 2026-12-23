"""wren_probe10.py: what the trained 8-block wren hybrids (train_wren10.py, 3 seeds per pattern) can and cannot do. Card 1 (runs.sh probe).
  random   lesson 9's copying test, unchanged: a start token, L random tokens (ids 1..4095, seed 5000 * L + i, 20 texts), then the same
           L again; loss and top-1 accuracy on the second copy from its second token (L up to 127: wren reads 256 tokens). wren never
           saw random text: every pattern scores near 0 (a first CPU try), so it is kept only as a record.
  copy     the same test on ordinary text: a start token, the first L tokens of a held-out story (20 stories, chosen below, no start
           token inside the L), then the same L tokens again; loss and top-1 accuracy on the second copy from its second token, and on
           the first copy (the reference: what the story alone lets a model guess).
  names    name recall over a distance (lesson 9's older tiny_recall.py, beyond_attention/src/recall/): "Once upon a time, there was a
           little dog named NAME." + d filler tokens of held-out text + " One day, NAME"; loss on the name's pieces after its first
           (" Z" can be guessed, "u" "bo" need the earlier mention), against a control whose first mention is another made-up name.
           10 names x 8 fillers, d = 16, 64, 128, 192.
  split    held-out loss on the first 2,000 validation windows, split by whether the pair (current token, next token) already occurred
           earlier in the same window ("seen pair") or not (lesson 9's split, unchanged).
  heads    for every attention layer of every model: each head's copy score on the story copying test at L = 64 and 127: the share of the second
           copy's tokens (from its second) where the head's largest weight lands on the token to copy (the token after the earlier copy
           of the current token); and its mean weight there. The teacher-forced form of Wu et al.'s retrieval score (arXiv 2404.15574).
  remove   for the hybrids and the all-attention model: each block's mixer switched off in turn (its output set to 0, the feed-forward
           layer kept): held-out loss on the first 500 validation windows, story copy accuracy at L = 64 and 127, name recall at d = 128.
  name_heads  the same copy score on the name test at d = 128: at each later piece of the second mention, does the head's largest
           weight land on the same piece of the first mention?
  headoff  for the 1-in-4 hybrids: the 4 heads with the highest name copy score switched off (their 32 numbers set to 0 before
           the output table) against 4 random attention heads, 10 draws (never the best 4).
-> out/wren_probe10.json (merged: each call adds its patterns)"""
import json, os, sys, time
import numpy as np, torch
import torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from train_wren10 import load, C, PATTERNS
SEEDS = [0, 1, 2]
COPY_L = [16, 32, 64, 127]; HEAD_L = [64, 127]; N_TEXT = 20; N_WIN = 2000; N_WIN_RM = 500


NAMES = ["Zubo", "Kexa", "Vimbo", "Tolka", "Quenn", "Pibsy", "Draxo", "Fennik", "Moxa", "Jurbi"]
DIST = [16, 64, 128, 192]; N_FILL = 8


def rand_ids(L, i):
    r = np.random.default_rng(5000 * L + i).integers(1, 4096, L)
    return np.concatenate([[C.EOT], r, r])


_ST = None
def story_starts():
    """Start of every 10th held-out story that runs at least 128 tokens before the next start token (the first 20 used)."""
    global _ST
    if _ST is None:
        va = np.asarray(C.load_bin("val")[:2000000]); e = np.flatnonzero(va == C.EOT)
        ok = [int(a) + 1 for a, b in zip(e, e[1:]) if b - a > 128]
        _ST = (va, ok[::10][:N_TEXT])
    return _ST


def copy_ids(L, i):
    va, st = story_starts(); t = va[st[i]:st[i] + L].astype(np.int64)
    return np.concatenate([[C.EOT], t, t])


def name_texts():
    """(ids, start, end) of the scored pieces, for the mentioned name and its control, per distance."""
    va = np.asarray(C.load_bin("val")); rng = np.random.default_rng(7); fill = []
    while len(fill) < N_FILL:
        a = int(rng.integers(0, len(va) - max(DIST) - 1)); w = va[a:a + max(DIST)].astype(np.int64)
        if (w == C.EOT).any(): continue
        fill.append(w.tolist())
    pre, mid = C.encode("Once upon a time, there was a little dog named"), C.encode(" One day,")
    out = {}
    for d in DIST:
        seen, ctrl = [], []
        for i, n in enumerate(NAMES):
            other = NAMES[(i + 5) % len(NAMES)]; pn = C.encode(" " + n)
            for f in fill:
                for first, store in ((n, seen), (other, ctrl)):
                    ids = [C.EOT] + pre + C.encode(" " + first) + C.encode(".") + f[:d] + mid + pn
                    store.append((ids, len(ids) - len(pn) + 1, len(ids)))
        out[d] = (seen, ctrl)
    return out


@torch.no_grad()
def piece_loss(m, items):
    Lm = max(len(x[0]) for x in items)
    x = torch.tensor([ids + [0] * (Lm - len(ids)) for ids, _, _ in items], device="cuda")
    with torch.autocast("cuda", dtype=torch.bfloat16):
        lp = F.log_softmax(m(x)[0].float(), -1)
    return [float(-lp[b, a - 1:e - 1].gather(-1, x[b, a:e, None]).mean()) for b, (_, a, e) in enumerate(items)]


@torch.no_grad()
def names(m, NT, ds=DIST):
    res = []
    for d in ds:
        seen, ctrl = NT[d]; ls, lc = np.mean(piece_loss(m, seen)), np.mean(piece_loss(m, ctrl))
        res.append(dict(d=d, seen=round(float(ls), 3), control=round(float(lc), 3), benefit=round(float(lc - ls), 3)))
    return res


def windows():
    va = C.load_bin("val"); n = min(N_WIN, (len(va) - 1) // C.CTX)
    xy = np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(n)])
    seen = np.zeros((n, C.CTX), bool)
    for w in range(n):
        s = set()
        for t in range(C.CTX):
            p = (xy[w, t], xy[w, t + 1]); seen[w, t] = p in s; s.add(p)
    return torch.from_numpy(xy), torch.from_numpy(seen)


@torch.no_grad()
def split(m, xy, seen):
    tot = torch.zeros(2, dtype=torch.float64); cnt = torch.zeros(2, dtype=torch.float64)
    for b0 in range(0, len(xy), 100):
        x = xy[b0:b0 + 100].cuda(); sm = seen[b0:b0 + 100].cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(x[:, :-1])[0]
        nll = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), x[:, 1:].reshape(-1), reduction="none").view(sm.shape)
        for k, mk in enumerate([~sm, sm]):
            tot[k] += nll[mk].double().sum().cpu(); cnt[k] += mk.sum().cpu()
    return dict(new=round(float(tot[0] / cnt[0]), 4), seen=round(float(tot[1] / cnt[1]), 4), share_seen=round(float(cnt[1] / cnt.sum()), 4))


@torch.no_grad()
def loss_on(m, xy, n):
    tot, cnt = 0.0, 0
    for b0 in range(0, n, 100):
        x = xy[b0:min(n, b0 + 100)].cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(x[:, :-1])[0]
        tot += F.cross_entropy(lg.float().reshape(-1, C.VOCAB), x[:, 1:].reshape(-1), reduction="sum").item(); cnt += x[:, 1:].numel()
    return round(tot / cnt, 4)


@torch.no_grad()
def copy(m, Ls=COPY_L, make=None):
    make = make or copy_ids; res = []
    for L in Ls:
        ids = torch.tensor(np.stack([make(L, i) for i in range(N_TEXT)]), device="cuda")
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(ids)[0].float()
        lp = F.log_softmax(lg, -1); tgt = ids[:, 1:]
        nll = -lp[:, :-1].gather(2, tgt[..., None])[..., 0]                      # (N, 2L): predicting token t+1 from t
        sec = nll[:, L + 1:]                                                      # targets: the second copy from its second token
        acc = (lp[:, L + 1:-1].argmax(-1) == tgt[:, L + 1:]).float()
        acc1 = (lp[:, 1:L].argmax(-1) == tgt[:, 1:L]).float()                  # the first copy, from its second token
        res.append(dict(L=L, second=round(float(sec.mean()), 3), acc=round(float(acc.mean()), 3), first=round(float(nll[:, 1:L].mean()), 3),
                        first_acc=round(float(acc1.mean()), 3),
                        acc_each=[round(float(a), 3) for a in acc.mean(1)]))
    return res


@torch.no_grad()
def heads(m):
    """Copy score per head of every attention block, from the recorded weights (record=True computes softmax explicitly)."""
    out = {}
    for L in HEAD_L:
        ids = torch.tensor(np.stack([copy_ids(L, i) for i in range(N_TEXT)]), device="cuda")
        rec = m(ids, record=True)[3]
        q = torch.arange(L + 1, 2 * L, device="cuda")            # query positions: second copy, tokens r_1 .. r_{L-1} (position L + k)
        k = q - L + 1                                             # the token to copy, r_{k+1}, sits at position k + 1 in the first copy
        for li, w in enumerate(rec["attn"]):
            if w is None:
                continue
            w = w.float()                                         # (N, H, T, T)
            wq = w[:, :, q, :]                                    # (N, H, L-1, T)
            at = wq.gather(3, k.view(1, 1, -1, 1).expand(w.shape[0], w.shape[1], -1, 1))[..., 0]
            hit = (wq.argmax(-1) == k.view(1, 1, -1)).float()
            out.setdefault(str(li), {})[str(L)] = dict(score=[round(float(x), 3) for x in hit.mean((0, 2))],
                                                       weight=[round(float(x), 3) for x in at.mean((0, 2))])
    return out


@torch.no_grad()
def name_heads(m, NT, d=128):
    """Copy score per head on the name test at distance d: at each later piece of the second mention, does the head's largest weight
    (from the token before it) land on the same piece in the first mention? Mentioned texts only; 80 texts."""
    seen, _ = NT[d]; hits, wts = {}, {}
    pre = len(C.encode("Once upon a time, there was a little dog named")) + 1          # the first mention starts here
    for ids, a, e in seen:
        x = torch.tensor([ids], device="cuda"); rec = m(x, record=True)[3]
        for li, w in enumerate(rec["attn"]):
            if w is None: continue
            w = w[0].float()                                                          # (H, T, T)
            for j in range(a, e):                                                     # piece j of the second mention, predicted at j - 1
                src = pre + (j - (e - (e - a) - 1))                                   # the same piece in the first mention
                hits.setdefault(li, []).append((w[:, j - 1].argmax(-1) == src).float()); wts.setdefault(li, []).append(w[:, j - 1, src])
    return {str(li): dict(score=[round(float(x), 3) for x in torch.stack(hits[li]).mean(0)], weight=[round(float(x), 3) for x in torch.stack(wts[li]).mean(0)]) for li in hits}


class Off:
    """Switch off one block's mixer (output 0), or some attention heads (their numbers set to 0 before the output table)."""
    def __init__(self, m, block=None, heads=None):
        self.hs = []
        if block is not None:
            self.hs.append(m.blocks[block].mix.register_forward_hook(lambda mod, i, o: (torch.zeros_like(o[0]), o[1])))
        for b, hl in (heads or {}).items():
            mix = m.blocks[b].mix; hd = mix.hd
            def pre(mod, args, hl=hl, hd=hd):
                y = args[0].clone()
                for h in hl: y[..., h * hd:(h + 1) * hd] = 0
                return (y,)
            self.hs.append(mix.o.register_forward_pre_hook(pre))
    def __enter__(self): return self
    def __exit__(self, *a):
        for h in self.hs: h.remove()


def acc_at(cp, L): return next(r["acc"] for r in cp if r["L"] == L)


def main(which):
    C.set_deterministic(); torch.manual_seed(0); xy, seen = windows(); NT = name_texts()
    P = os.path.join(H, "out/wren_probe10.json"); out = json.load(open(P)) if os.path.exists(P) else dict(runs={})
    out.update(date=time.strftime("%Y-%m-%d"), n_windows=len(xy), n_windows_remove=N_WIN_RM, copy_lengths=COPY_L, n_text=N_TEXT,
               name_dist=DIST, names=NAMES, n_fill=N_FILL, torch=torch.__version__, gpu=torch.cuda.get_device_name())
    for name, pat in [(k, v) for k, v in PATTERNS.items() if k in which]:
        for s in SEEDS:
            p = os.path.join(os.path.expanduser("~/kb_data/llm_architecture/l10"), f"{name}_s{s}.pt")
            if not os.path.exists(p):
                continue
            t0 = time.time(); m, cfg = load(name, s)
            r = dict(pattern=pat, split=split(m, xy, seen), copy=copy(m), random=copy(m, make=rand_ids), names=names(m, NT), loss500=loss_on(m, xy, N_WIN_RM))
            if "a" in pat:
                r["heads"] = heads(m); r["name_heads"] = name_heads(m, NT)
            if "a" in pat and name != "gate":
                rm = []
                for b in range(len(m.blocks)):
                    with Off(m, block=b):
                        cp = copy(m, [64, 127]); nm = names(m, NT, [128])[0]
                        rm.append(dict(block=b, kind=pat[b], loss500=loss_on(m, xy, N_WIN_RM), acc64=acc_at(cp, 64), acc127=acc_at(cp, 127), name128=nm["seen"], benefit128=nm["benefit"]))
                r["remove"] = rm
            if name == "r4":
                sc = r["name_heads"]; cand = [(sc[li]["score"][h], int(li), h) for li in sc for h in range(cfg.n_head)]
                best = sorted(cand, reverse=True)[:4]; rest = [(li, h) for _, li, h in cand if (_, li, h) not in best]
                def run(hs):
                    d = {}
                    for li, h in hs: d.setdefault(li, []).append(h)
                    with Off(m, heads=d):
                        cp = copy(m, [64, 127]); nm = names(m, NT, [128])[0]
                        return dict(heads=[[li, h] for li, h in hs], loss500=loss_on(m, xy, N_WIN_RM), acc64=acc_at(cp, 64), acc127=acc_at(cp, 127), name128=nm["seen"], benefit128=nm["benefit"])
                rng = np.random.default_rng(100 + s)
                r["headoff"] = dict(best=run([(li, h) for _, li, h in best]),
                                    random=[run([rest[j] for j in rng.choice(len(rest), 4, replace=False)]) for _ in range(10)])
            r["seconds"] = round(time.time() - t0, 1)
            out["runs"][f"{name}_s{s}"] = r
            print(name, s, r["split"], [(c["L"], c["first_acc"], c["acc"]) for c in r["copy"]], [(n["d"], n["benefit"]) for n in r["names"]], r["loss500"], r["seconds"], "s", flush=True)
            del m; torch.cuda.empty_cache()
            json.dump(out, open(P, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1].split(","))   # pattern names, comma-separated (runs.sh splits them over holds)
