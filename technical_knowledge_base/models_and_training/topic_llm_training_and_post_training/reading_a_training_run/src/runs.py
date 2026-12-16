"""runs.py: lesson 2's runs. Many short wren (and a few finch) pretraining runs on the course's world, each identical to
the world's pretrain.py step (its lr_at and param_groups are imported; model built by common.build; AdamW (0.9, 0.95),
eps 1e-8, weight decay 0.1 on matrices, clipping at 1.0, bf16 autocast) except for the one setting a run changes.

Run from this folder (GPU, under the world's bench lock), one group at a time:
  sh ../../src/world/gpu.sh l2 $P runs.py <group>      # P = the world's venv python (src/world/README.md)
Groups: lr, finch, seeds, sched, warm, batch, repeat, spike, bugs, noise. Each writes out/<group>.json (compact: per-step
training loss and gradient norm as arrays, held-out loss every --eval-every steps on 512 validation windows, and the
full-validation held-out loss at the end). Training states saved for branching go to ~/kb_data/llm_training/l2/
(outside the repo).

The reference run (every group varies one thing from it): wren, 2,000 steps of 64 windows x 256 tokens = 16,384 tokens
(32,768,000 tokens in all, one pass: no window repeated), peak learning rate 3e-3, 300 warmup steps, cosine to 10% of the
peak, model seed 0, data order seed 0.
"""
import copy, json, math, os, sys, time

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C          # noqa: E402
import pretrain as PT       # noqa: E402  (lr_at, param_groups: the world's own step)

OUT = os.path.join(HERE, "out")
STATE = os.path.join(C.KB, "l2")
DEV = "cuda"
T = C.CTX
TR = None


def r(x, d=5):
    return float(f"{float(x):.{d}g}")


def train_bin():
    global TR
    if TR is None:
        TR = C.load_bin("train")
    return TR


VAL = None


@torch.no_grad()
def heldout(model, n=512):
    """Held-out loss (nats per token) on the TinyStories validation split, cut into non-overlapping windows of 257 tokens
    as in common.heldout_loss. n=None: all 19,003 windows (the canonical number, equal to common.heldout_loss up to
    rounding); n=512: windows spread evenly over the whole split (the first windows of the split are easier than average,
    so the world's quick estimate on the first 512 reads low), the estimate logged during a run."""
    global VAL
    if VAL is None:
        va = C.load_bin("val"); m = (len(va) - 1) // T
        VAL = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(m)])).to(DEV)
    m = VAL.shape[0]
    idx = torch.arange(m, device=DEV) if not n else torch.linspace(0, m - 1, n, device=DEV).round().long()
    model.eval(); tot = 0.0
    for b0 in range(0, len(idx), 256):
        xy = VAL[idx[b0:b0 + 256]]
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(xy[:, :-1])[0]
        tot += F.cross_entropy(lg.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="sum").item()
    model.train()
    return tot / (len(idx) * T)


def lr_fn(cfg):
    steps, peak, warm, sched = cfg["steps"], cfg["peak"], cfg["warmup"], cfg["schedule"]
    ff = cfg.get("final_frac", 0.1)
    plan = cfg.get("plan_steps", steps)     # a cosine planned for plan_steps, possibly stopped earlier

    def f(k):
        if cfg.get("lr_stuck"):              # bug: the schedule is never stepped, the rate stays at its first value
            return peak / warm
        if sched == "wsd_branch":            # constant until decay_start, then linear to ff*peak at steps
            if k < warm:
                return peak * (k + 1) / warm
            d0 = cfg["decay_start"]
            if k < d0:
                return peak
            p = (k - d0) / max(1, steps - d0)
            return peak * (1 - (1 - ff) * p)
        if sched == "cosine0":
            if k < warm:
                return peak * (k + 1) / warm
            p = (k - warm) / max(1, plan - warm)
            return peak * 0.5 * (1 + math.cos(math.pi * p))
        if sched == "cosine" and plan != steps:
            return PT.lr_at(k, plan, peak, warm, "cosine", ff)
        if sched == "custom":
            return cfg["custom"](k)
        return PT.lr_at(k, steps, peak, warm, sched, ff)
    return f


def windows_for(cfg):
    """The data order: one pass over the shuffled windows, or (repeat) a slice of `unique` windows, reshuffled each epoch."""
    tr = train_bin()
    n_win = (len(tr) - 1) // T
    perm = np.random.default_rng(cfg.get("data_seed", 0)).permutation(n_win)
    B, steps = cfg["batch"], cfg["steps"]
    U = cfg.get("unique")
    if not U:
        need = B * steps
        assert need <= n_win
        return perm[:need].reshape(steps, B)
    pool = perm[:U]
    out, ep = [], 0
    while len(out) * U < B * steps:
        out.append(np.random.default_rng(1000 + ep).permutation(pool)); ep += 1
    return np.concatenate(out)[:B * steps].reshape(steps, B)


def get_batch(ix):
    tr = train_bin()
    return torch.from_numpy(np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in ix])).to(DEV, non_blocking=True)


def make(cfg):
    model = C.build(cfg.get("size", "wren"), DEV, cfg.get("seed", 0))
    opt = torch.optim.AdamW(PT.param_groups(model, cfg.get("wd", 0.1)), lr=cfg["peak"], betas=(0.9, 0.95), eps=1e-8,
                            fused=True)
    return model, opt


def train(cfg, model=None, opt=None, start=0):
    """One run. cfg keys: name, size, steps, batch, peak, warmup, schedule, seed, data_seed, unique, clip, bug,
    eval_every, eval_n, save_at (steps after which the full training state is kept in memory), skip (a list of
    [from, to) step ranges whose batches are replaced by the next unused windows), early_stop (stop when the
    smoothed training loss reaches this), full_heldout."""
    C.set_deterministic()
    if model is None:
        model, opt = make(cfg)
    lr = lr_fn(cfg)
    W = windows_for(cfg) if not cfg.get("skip") else None
    if cfg.get("skip"):                      # rewind-and-skip: the skipped steps' batches are never used
        tr = train_bin(); n_win = (len(tr) - 1) // T
        perm = np.random.default_rng(cfg.get("data_seed", 0)).permutation(n_win)
        B = cfg["batch"]; rows = []; nxt = 0
        for k in range(cfg["steps"]):
            for a, b in cfg["skip"]:
                if k == a:
                    nxt += (b - a) * B
            rows.append(perm[nxt:nxt + B]); nxt += B
        W = np.stack(rows)
    clip = cfg.get("clip", 1.0)
    bug = cfg.get("bug")
    ev, evn = cfg.get("eval_every", 50), cfg.get("eval_n", 512)
    loss_a, gn_a, lr_a, evals, saved = [], [], [], [], {}
    if start == 0:
        evals.append([0, r(heldout(model, evn))])
    ema, beta = None, 0.98
    t0 = time.time()
    for k in range(start, cfg["steps"]):
        cur = lr(k)
        for g in opt.param_groups:
            g["lr"] = cur
        xy = get_batch(W[0] if bug == "stuck" else W[k])
        inj = cfg.get("inject")
        if inj and inj[0] <= k < inj[1]:       # a bad shard: windows of uniformly random token ids (garbage text)
            gen = torch.Generator(device="cpu").manual_seed(k)
            xy = torch.randint(1, C.BASE_VOCAB, xy.shape, generator=gen).to(DEV)
        x, y = xy[:, :-1], xy[:, 1:]
        if bug == "noshift":
            y = x                            # targets not shifted: each position is graded on its own token
        if bug == "shuffled":
            y = y[torch.roll(torch.arange(y.shape[0], device=DEV), 1)]   # each window graded on another window's text
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(x, y)[1]
        loss.backward()
        cl = None if cfg.get("noclip_at") == k else clip
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), cl if cl else float("inf"))
        opt.step()
        if bug != "nozero":
            opt.zero_grad(set_to_none=True)
        lv = loss.item()
        if not math.isfinite(lv):
            loss_a.append(None); gn_a.append(None); lr_a.append(r(cur, 4))
            print(cfg["name"], "non-finite loss at step", k + 1, flush=True)
            break
        loss_a.append(round(lv, 4)); gn_a.append(r(gn.item(), 4)); lr_a.append(r(cur, 4))
        ema = lv if ema is None else beta * ema + (1 - beta) * lv
        if (k + 1) % ev == 0:
            evals.append([k + 1, r(heldout(model, evn))])
        if k + 1 in cfg.get("save_at", []):
            saved[k + 1] = (copy.deepcopy(model.state_dict()), copy.deepcopy(opt.state_dict()))
        if cfg.get("early_stop") and k > 50 and ema / (1 - beta ** (k + 1 - start)) <= cfg["early_stop"]:
            break
    wall = time.time() - t0
    out = {k: v for k, v in cfg.items() if k not in ("custom",)}
    out.update({"start": start, "loss": loss_a, "gn": gn_a, "lr": lr_a, "evals": evals, "wall_s": round(wall, 1),
                "steps_done": start + len(loss_a)})
    if cfg.get("full_heldout", True) and loss_a and loss_a[-1] is not None:
        th = time.time(); out["heldout_full"] = r(heldout(model, None), 6); out["heldout_s"] = round(time.time() - th, 1)
    print(cfg["name"], "steps", out["steps_done"], "final loss", loss_a[-1] if loss_a else None,
          "heldout", out.get("heldout_full"), round(wall, 1), "s", flush=True)
    return out, model, opt, saved


REF = dict(size="wren", steps=2000, batch=64, peak=3e-3, warmup=300, schedule="cosine", seed=0, data_seed=0)


def cfg(**kw):
    c = dict(REF); c.update(kw); return c


def save(group, obj):
    os.makedirs(OUT, exist_ok=True)
    obj["torch"] = torch.__version__
    with open(os.path.join(OUT, group + ".json"), "w") as f:
        json.dump(obj, f, separators=(",", ":"))
    print("written", group, flush=True)


def g_lr():
    runs = []
    for p in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        runs.append(train(cfg(name="lr_%g" % p, peak=p))[0])
    save("lr", {"runs": runs})


def g_lr2():
    runs = [train(cfg(name="lr_%g" % p, peak=p))[0] for p in (2e-3, 6e-3, 2e-2)]
    save("lr2", {"runs": runs})


def g_check():
    """the fast held-out function against the world's common.heldout_loss on one short run"""
    o, model, _, _ = train(cfg(name="check", steps=200))
    save("check", {"fast": heldout(model, None), "world": C.heldout_loss(model), "spaced512": heldout(model, 512),
                   "first512": C.heldout_loss(model, 512)})


def g_finch():
    runs = []
    for p in (3e-4, 1e-3, 3e-3, 1e-2):
        runs.append(train(cfg(name="finch_lr_%g" % p, size="finch", peak=p))[0])
    save("finch", {"runs": runs})


def g_seeds():
    runs = []
    for s in (1, 2):
        for p in (1e-3, 3e-3, 1e-2):
            runs.append(train(cfg(name="lr_%g_seed%d" % (p, s), peak=p, seed=s, data_seed=s))[0])
    save("seeds", {"runs": runs})


def g_sched():
    runs = []
    # cosine runs planned for three lengths, and one planned for 4,000 steps
    for n in (1000, 2000, 4000):
        runs.append(train(cfg(name="cos_%d" % n, steps=n))[0])
    runs.append(train(cfg(name="cos0_2000", schedule="cosine0"))[0])
    # one constant run to 4,000 steps, states kept at 800, 1,600 and 3,200; a 20% linear decay branches from each
    c = cfg(name="const_4000", steps=4000, schedule="constant", save_at=[800, 1600, 3200])
    o, model, opt, saved = train(c); runs.append(o)
    for d0, n in ((800, 1000), (1600, 2000), (3200, 4000)):
        m, op = make(c); m.load_state_dict(saved[d0][0]); op.load_state_dict(saved[d0][1])
        b = cfg(name="wsd_%d" % n, steps=n, schedule="wsd_branch", decay_start=d0)
        runs.append(train(b, m, op, start=d0)[0])
    save("sched", {"runs": runs})


def g_warm():
    runs = []
    for p in (3e-3, 1e-2):
        for w in (1, 30, 100, 300, 1000):
            runs.append(train(cfg(name="warm%d_lr%g" % (w, p), peak=p, warmup=w))[0])
    save("warm", {"runs": runs})


def g_batch():
    """Steps and tokens to reach target losses at batch sizes 8 to 512 windows, constant rate after 100 warmup steps,
    three peaks per batch around 3e-3 x sqrt(batch/64). Training loss on fresh windows (one pass) estimates held-out."""
    runs = []
    for B in (8, 16, 32, 64, 128, 256, 512):
        base = 3e-3 * math.sqrt(B / 64)
        for f in (0.5, 1.0, 2.0):
            p = base * f
            max_tok = 90e6
            steps = int(max_tok // (B * T))
            c = cfg(name="b%d_lr%.3g" % (B, p), batch=B, peak=p, warmup=100, schedule="constant", steps=steps,
                    early_stop=2.30, eval_every=10 ** 9, full_heldout=False)
            o = train(c)[0]
            runs.append(o)
    save("batch", {"runs": runs})


def g_batch_low():
    """Review round 1: at loss 2.3 the best of the three rates for 8, 16 and 32 windows was the lowest tried (0.5x), so
    the optimum was not bracketed. One lower rate (0.25x) for each of the three, and 0.125x for 8 windows; same setup
    as g_batch. Saved compactly (no per-step rate, norm to 2 places)."""
    runs = []
    for B, fs in ((8, (0.25, 0.125)), (16, (0.25,)), (32, (0.25,))):
        base = 3e-3 * math.sqrt(B / 64)
        for f in fs:
            p = base * f
            steps = int(90e6 // (B * T))
            c = cfg(name="b%d_lr%.3g" % (B, p), batch=B, peak=p, warmup=100, schedule="constant", steps=steps,
                    early_stop=2.30, eval_every=10 ** 9, full_heldout=False)
            o = train(c)[0]
            o.pop("lr", None); o["gn"] = [round(x, 2) for x in o["gn"]]
            runs.append(o)
    save("batch_low", {"runs": runs})


def grad_flat(model, xy):
    model.zero_grad(set_to_none=True)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = model(xy[:, :-1], xy[:, 1:])[1]
    loss.backward()
    g = torch.cat([p.grad.float().flatten() for p in model.parameters()])
    model.zero_grad(set_to_none=True)
    return g


def g_noise():
    """The gradient noise scale along the reference run (McCandlish et al. 2018, appendix A.1): at steps 0 (birth), 100,
    300, 1,000 and 2,000, the gradient of 1,024 unused windows in 16 groups of 64. |G_64|^2 is the mean squared norm of
    the 16 small-batch gradients, |G_1024|^2 that of their mean; then |G|^2 ~ (1024|G_1024|^2 - 64|G_64|^2) / 960 and
    tr(Sigma) ~ (|G_64|^2 - |G_1024|^2) / (1/64 - 1/1024), and B_simple = tr(Sigma) / |G|^2, in windows of 256 tokens."""
    marks = [100, 300, 1000, 2000]
    c = cfg(name="ref_noise", save_at=marks)
    o, model, opt, saved = train(c)
    tr = train_bin(); n_win = (len(tr) - 1) // T
    perm = np.random.default_rng(0).permutation(n_win)
    probe = perm[-1024 * 3:]                      # windows the run never sees (it uses perm[:128000])
    res = []
    m0, _ = make(c)
    for step in [0] + marks:
        m = m0 if step == 0 else make(c)[0]
        if step:
            m.load_state_dict(saved[step][0])
        est = []
        for rep in range(3):
            gs = [grad_flat(m, get_batch(probe[rep * 1024 + 64 * i: rep * 1024 + 64 * (i + 1)])) for i in range(16)]
            small = float(np.mean([float(g.pow(2).sum()) for g in gs]))
            big = float(torch.stack(gs).mean(0).pow(2).sum())
            G2 = (1024 * big - 64 * small) / 960
            S = (small - big) / (1 / 64 - 1 / 1024)
            est.append({"g64_sq": r(small), "g1024_sq": r(big), "G2": r(G2), "trS": r(S), "B_simple_windows": r(S / G2)})
        res.append({"step": step, "reps": est})
        print("noise", step, [e["B_simple_windows"] for e in est], flush=True)
    save("noise", {"run": {k: o[k] for k in ("name", "steps_done", "heldout_full")}, "points": res})


def g_repeat():
    runs = []
    for U in (None, 32000, 8000, 2000, 500):
        runs.append(train(cfg(name="unique_%s" % (U or "all"), unique=U))[0])
    save("repeat", {"runs": runs})


def g_spike(peak=3e-2, at=250, skip=200):
    """What to do when a run goes bad: the peak-0.03 run (loss climbing once warmup ends) rewound to step `at`, then
    (1) replayed unchanged (does it repeat exactly?), (2) with the next `skip` batches skipped, (3) with the learning rate
    cut to a third from there on (the same schedule shape, 0.01 at its peak)."""
    base = cfg(name="spike_base", peak=peak, save_at=[at])
    o, model, opt, saved = train(base)
    runs = [o]
    orig = lr_fn(base)
    for name, extra in (("replay", {}), ("skip", {"skip": [[at, at + skip]]}),
                        ("lower", {"schedule": "custom", "custom": (lambda k: orig(k) / 3)})):
        m, op = make(base); m.load_state_dict(saved[at][0]); op.load_state_dict(saved[at][1])
        c = cfg(name="spike_" + name, peak=peak, **extra)
        runs.append(train(c, m, op, start=at)[0])
    save("spike", {"at": at, "skip": skip, "runs": runs})


def g_inject(at=1000):
    """Bad data: the reference run, at step `at`, given garbage batches (uniformly random token ids): one batch with
    clipping, one batch without clipping (for that step only), and ten batches in a row with clipping. 300 steps after."""
    base = cfg(name="inject_base", save_at=[at])
    o, model, opt, saved = train(base)
    runs = [o]
    for name, extra in (("one", {"inject": [at, at + 1]}), ("one_noclip", {"inject": [at, at + 1], "noclip_at": at}),
                        ("ten", {"inject": [at, at + 10]})):
        m, op = make(base); m.load_state_dict(saved[at][0]); op.load_state_dict(saved[at][1])
        c = cfg(name="inject_" + name, eval_every=10, **extra)
        runs.append(train(c, m, op, start=at)[0])
    save("inject", {"at": at, "runs": runs})


def g_bugs():
    runs = []
    for b in ("noshift", "stuck", "shuffled", "nozero"):
        runs.append(train(cfg(name="bug_" + b, bug=b))[0])
    runs.append(train(cfg(name="bug_lrstuck", lr_stuck=True))[0])
    save("bugs", {"runs": runs})


if __name__ == "__main__":
    for g in sys.argv[1:]:
        globals()["g_" + g]()
