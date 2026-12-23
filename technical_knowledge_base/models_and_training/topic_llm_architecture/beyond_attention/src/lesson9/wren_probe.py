"""wren_probe.py: what the trained wren models (train_wren9.py, 3 seeds per kind) can and cannot do. Card 0 (runs.sh probe).
  split    held-out loss on the first 2,000 validation windows (512,000 targets), split by whether the target can be copied:
           the pair (current token, next token) already occurred earlier in the same window ("seen pair") or not.
  copy     a start token, L random tokens (ids 1..4095, seed 5000 * L + i, 20 texts), then the same L again: loss and top-1
           accuracy on the second copy from its second token (L up to 127: wren reads 256 tokens).
  forms    for one gated model (seed 0): the parallel form against the recurrent form, token by token, on the first held-out
           window: the largest difference in any logit; and 40 tokens generated greedily both ways.
  gates    for the gated models: the forget factor a_t each token chose, averaged over heads, layers and held-out targets, at the
           start token (a new story begins) and elsewhere, and the token ids that keep most and least.
  speed    for the gated model of seed 0: one forward pass over 64 windows of 256 tokens, parallel form against the loop.
  memory   numbers each model keeps: attention's cache per token (2 x layers x width) against the fixed state.
-> out/wren_probe.json"""
import json, os, sys, time
import numpy as np, torch
import torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from train_wren9 import load, C
KINDS = ["attn", "linear", "decay", "gate", "ssm"]; SEEDS = [0, 1, 2]
COPY_L = [16, 32, 64, 127]; N_TEXT = 20; N_WIN = 2000


def windows():
    va = C.load_bin("val"); n = min(N_WIN, (len(va) - 1) // C.CTX)
    xy = np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(n)])
    seen = np.zeros((n, C.CTX), bool)                                    # target t: pair (x_t, x_{t+1}) seen at some j < t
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
def copy(m):
    res = []
    for L in COPY_L:
        sec, acc = [], []
        for i in range(N_TEXT):
            r = np.random.default_rng(5000 * L + i).integers(1, 4096, L)
            ids = torch.tensor(np.concatenate([[C.EOT], r, r])[None], device="cuda")
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lg = m(ids)[0][0].float()
            lp = F.log_softmax(lg, -1); tgt = ids[0, 1:]
            nll = -lp[:-1].gather(1, tgt[:, None])[:, 0]
            sec.append(nll[L + 1:].mean().item()); acc.append((lp[L + 1:-1].argmax(-1) == tgt[L + 1:]).float().mean().item())
        res.append(dict(L=L, second=round(float(np.mean(sec)), 3), acc=round(float(np.mean(acc)), 3)))
    return res


@torch.no_grad()
def forms(m, xy):
    x = xy[:1, :-1].cuda()
    par = m(x)[0][0].float()
    cache = []; rec = torch.cat([m(x[:, t:t + 1], cache=cache)[0][0] for t in range(x.shape[1])]).float()
    prompt = torch.tensor([[C.EOT] + C.encode("Once upon a time, there was a little dog named")], device="cuda")
    g1 = prompt.clone()
    for _ in range(40):                                                  # parallel: the whole text again at every step
        g1 = torch.cat([g1, m(g1)[0][:, -1:].argmax(-1)], 1)
    cache = []; lg = m(prompt, cache=cache)[0][:, -1:]; g2 = prompt.clone()
    for _ in range(40):                                                  # recurrent: only the state is kept
        nxt = lg.argmax(-1); g2 = torch.cat([g2, nxt], 1); lg = m(nxt, cache=cache)[0][:, -1:]
    return dict(max_logit_diff=float((par - rec).abs().max()), same_text=bool(torch.equal(g1, g2)),
                text=C.decode(g2[0, prompt.shape[1]:].tolist()), state_numbers_per_layer=int(cache[0]["S"][0].numel() + cache[0]["z"][0].numel()))


@torch.no_grad()
def gates(m, xy):
    vals = []                                                            # (layers, tokens): a_t averaged over heads
    hook = []
    for b in m.blocks:
        hook.append(b.mix.g.register_forward_hook(lambda mod, inp, outp: vals.append(torch.exp(-F.softplus(outp.float())).mean(-1))))
    x = xy[:500, :-1].cuda()
    for b0 in range(0, len(x), 100):
        m(x[b0:b0 + 100])
    for h in hook: h.remove()
    a = torch.stack([torch.cat(vals[i::len(m.blocks)]) for i in range(len(m.blocks))])   # (layers, windows, T)
    ids = x.cpu(); am = a.mean(0).cpu()                                  # averaged over layers too
    eot = ids == C.EOT
    per = {}
    for tid in torch.unique(ids).tolist():
        mk = ids == tid
        if mk.sum() >= 50: per[tid] = (float(am[mk].mean()), int(mk.sum()))
    order = sorted(per, key=lambda t: per[t][0])
    show = lambda ts: [[C.decode([t]), round(per[t][0], 3), per[t][1]] for t in ts]
    return dict(at_start=round(float(am[eot].mean()), 3), elsewhere=round(float(am[~eot].mean()), 3), n_start=int(eot.sum()),
                per_layer_start=[round(float(a[l].cpu()[eot].mean()), 3) for l in range(a.shape[0])],
                per_layer_else=[round(float(a[l].cpu()[~eot].mean()), 3) for l in range(a.shape[0])],
                lowest=show(order[:8]), highest=show(order[-8:]), the=show([C.encode(" the")[0], C.encode(".")[0]]))


@torch.no_grad()
def speed(m, xy):
    x = xy[:64, :-1].cuda(); res = {}
    for name, f in [("parallel", lambda: m(x)), ("loop", lambda: [m(x[:, t:t + 1], cache=c) for c in [[]] for t in range(x.shape[1])])]:
        f(); torch.cuda.synchronize(); ts = []
        for _ in range(3):
            t0 = time.time(); f(); torch.cuda.synchronize(); ts.append(time.time() - t0)
        res[name + "_s"] = round(min(ts), 4)
    return res


def main():
    C.set_deterministic(); xy, seen = windows(); out = dict(date=time.strftime("%Y-%m-%d"), n_windows=len(xy), copy_lengths=COPY_L, n_text=N_TEXT, runs={})
    for k in KINDS:
        for s in SEEDS:
            p = os.path.join(os.path.expanduser("~/kb_data/llm_architecture/l9"), f"{k}_s{s}.pt")
            if not os.path.exists(p):
                continue
            m, cfg = load(k, s)
            out["runs"][f"{k}_s{s}"] = dict(split=split(m, xy, seen), copy=copy(m))
            print(k, s, out["runs"][f"{k}_s{s}"], flush=True)
            if k == "gate" and s == 0:
                out["forms"] = forms(m, xy); print(out["forms"], flush=True)
                out["speed"] = speed(m, xy); print(out["speed"], flush=True)
            if k == "gate":
                out["runs"][f"{k}_s{s}"]["gates"] = gates(m, xy); print(out["runs"][f"{k}_s{s}"]["gates"], flush=True)
    D, Lr = 256, 6
    out["memory"] = dict(attn_cache_per_token=2 * Lr * D, fixed_state=Lr * 8 * (32 * 32 + 32), ctx=256)
    json.dump(out, open(os.path.join(H, "out/wren_probe.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
