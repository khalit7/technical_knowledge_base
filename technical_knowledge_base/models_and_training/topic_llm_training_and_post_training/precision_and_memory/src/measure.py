"""measure.py: every measurement of lesson 3 (Precision and memory), on the course's world (src/world).

Run on the GPU under the bench lock, through this folder's runner (one acquisition for several parts):
  sh run_gpu.sh <world venv python> formats ledger underflow runs batch speed r1extra
  formats (CPU): the formats' limits and the update that vanishes; ledger: the memory ledger of a step, wren and heron;
  underflow: fp16 gradients at wren's first step and on robin-base; runs: wren, 3,000 steps, five precisions, scored in
  bf16 and fp32, with logit probes; batch: heron peak memory against batch; speed: tokens/s, compile, fused AdamW, FLOPs, MFU;
  r1extra (review round 1): the SM clock under load and MFU against the batch.
  r2 (review round 2): the two candidate mechanisms of the unscaled fp16 run, tested.
  r4 (review round 4): the output layer's rows after the unscaled and the scaled fp16 runs.
  r5 (review round 5): the hidden states' shared direction after the same two runs.
  r6 (final polish): heron's step timed piece by piece (blocks' forward and backward), plain and checkpointed.
Each part writes out/<part>.json. The training step is the world's (pretrain.py: lr_at, param_groups, AdamW betas
0.9/0.95, clipping 1.0, the seed-0 window order); only the precision, the batch and checkpointing change.
"""
import json, math, os, sys, time

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402
from pretrain import lr_at, param_groups  # noqa: E402

OUT = os.path.join(HERE, "out")
DEV = "cuda"
MiB = 2 ** 20


def save(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        json.dump(obj, f, indent=1)
    print("wrote", name, flush=True)


_tr, _perm = None, None


def batch(step, b=64, seed=0):
    """Windows step*b .. step*b+b-1 of the world's seed-0 shuffle (exactly pretrain.py's order)."""
    global _tr, _perm
    if _tr is None:
        _tr = C.load_bin("train")
        _perm = np.random.default_rng(seed).permutation((len(_tr) - 1) // C.CTX)
    ix = _perm[step * b:(step + 1) * b]
    xy = torch.from_numpy(np.stack([_tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(DEV)
    return xy[:, :-1], xy[:, 1:]


# ------------------------------------------------------------------------------------------------ formats (CPU)
def formats():
    out = {}
    for name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)]:
        fi = torch.finfo(dt)
        out[name] = {"bits": fi.bits, "max": float(fi.max), "min_normal": float(fi.tiny),
                     "min_subnormal": float(fi.tiny * fi.eps),
                     "eps": float(fi.eps), "decimal_digits": fi.resolution}
    # the vanishing update: a typical weight plus a small AdamW move, stored in each format
    w = 0.02
    for upd in [1e-3, 1e-4, 3e-5, 1e-5]:
        row = {}
        for name, dt in [("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)]:
            a = torch.tensor(w, dtype=dt)
            b = a + torch.tensor(upd, dtype=dt)
            row[name] = {"stored": float(a), "after": float(b), "moved": float(b - a)}
        out.setdefault("update", {})[str(upd)] = row
    # spacing of representable numbers near 0.02 and near 1
    for x in [0.02, 1.0]:
        for name, dt in [("bf16", torch.bfloat16), ("fp16", torch.float16), ("fp32", torch.float32)]:
            t = torch.tensor(x, dtype=dt)
            nxt = torch.nextafter(t, torch.tensor(10.0, dtype=dt))
            out.setdefault("spacing", {}).setdefault(str(x), {})[name] = float(nxt - t)
    # small numbers in fp16: the logit gradient at birth, about (1/4160)/16384
    g = (1 / 4160) / 16384
    out["birth_grad"] = {"value": g, "fp16": float(torch.tensor(g, dtype=torch.float16)),
                         "bf16": float(torch.tensor(g, dtype=torch.bfloat16)),
                         "fp16_scaled_65536": float(torch.tensor(g * 65536, dtype=torch.float16))}
    out["pi"] = {n: float(torch.tensor(math.pi, dtype=dt)) for n, dt in
                 [("fp32", torch.float32), ("bf16", torch.bfloat16), ("fp16", torch.float16)]}
    out["big"] = {"70000_fp16": float(torch.tensor(70000.0, dtype=torch.float16)),
                  "70000_bf16": float(torch.tensor(70000.0, dtype=torch.bfloat16))}
    save("formats", out)


# ------------------------------------------------------------------------------------------------ the memory ledger
class SavedCounter:
    """Counts the bytes autograd saves for backward, by storage (views of one storage count once), and sorts them:
    copies of weights (autocast's bf16 casts, or the weights themselves) against activations, by module kind."""

    def __init__(self, model):
        self.model = model
        self.pshapes = {tuple(p.shape) for p in model.parameters()}
        self.pptrs = {p.data_ptr() for p in model.parameters()}
        self.seen, self.cur, self.by = set(), ["other"], {}
        self.hooks = []
        for name, m in model.named_modules():
            if len(list(m.children())) == 0:
                kind = type(m).__name__
                if name.endswith("lm_head"):
                    kind = "lm_head"
                self.hooks.append(m.register_forward_pre_hook(lambda mod, inp, k=kind: (self.cur.append(k), None)[1]))
                self.hooks.append(m.register_forward_hook(lambda mod, inp, out: (self.cur.pop(), None)[1]))
        self.where = ["outside"]
        for i, blk in enumerate(model.blocks):
            self.hooks.append(blk.register_forward_pre_hook(lambda mod, inp, i=i: (self.where.append("block"), None)[1]))
            self.hooks.append(blk.register_forward_hook(lambda mod, inp, out: (self.where.pop(), None)[1]))
        # Attention, FFN modules: tensors saved inside their forward (SDPA, GELU) are labelled by the parent
        for name, m in model.named_modules():
            k = type(m).__name__
            if k in ("Attention", "FFN"):
                self.hooks.append(m.register_forward_pre_hook(lambda mod, inp, k=k: (self.cur.append(k), None)[1]))
                self.hooks.append(m.register_forward_hook(lambda mod, inp, out: (self.cur.pop(), None)[1]))

    def pack(self, t):
        try:
            st = t.untyped_storage()
            key = st.data_ptr()
            nb = st.nbytes()
        except Exception:
            return t
        if key in self.seen or nb == 0:
            return t
        self.seen.add(key)
        if t.data_ptr() in self.pptrs:
            kind = "weights (fp32, already counted)"
        elif tuple(t.shape) in self.pshapes and t.dtype in (torch.bfloat16, torch.float16):
            kind = "bf16 copies of weights"
        else:
            kind = self.where[-1] + " | " + self.cur[-1] + " " + str(t.dtype).replace("torch.", "")
        self.by[kind] = self.by.get(kind, 0) + nb
        return t

    def ctx(self):
        return torch.autograd.graph.saved_tensors_hooks(self.pack, lambda t: t)

    def remove(self):
        for h in self.hooks:
            h.remove()


def ledger_one(size, prec, b=64, ckpt=False, count=True):
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    base = torch.cuda.memory_allocated()
    A = lambda: (torch.cuda.memory_allocated() - base) / MiB
    P = lambda: (torch.cuda.max_memory_allocated() - base) / MiB
    model = C.build(size, DEV, 0)
    if prec == "bf16pure":
        model = model.to(torch.bfloat16)
    if ckpt:
        enable_ckpt(model)
    n = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-4, betas=(0.9, 0.95), eps=1e-8, fused=True)
    amp = torch.autocast("cuda", dtype=torch.bfloat16, enabled=(prec == "bf16"))
    r = {"size": size, "prec": prec, "batch": b, "ckpt": ckpt, "params": n}
    r["weights_MiB"] = A()
    x, y = batch(0, b)
    steps = []
    for s in range(3):   # step 0 creates Adam's states; steps 1 and 2 are the steady state
        torch.cuda.reset_peak_memory_stats()
        ph = {"start": A()}
        sc = SavedCounter(model) if (count and s == 2) else None
        with amp:
            if sc:
                with sc.ctx():
                    loss = model(x, y)[1]
            else:
                loss = model(x, y)[1]
        torch.cuda.synchronize()
        ph["after_forward"] = A(); ph["peak_forward"] = P()
        torch.cuda.reset_peak_memory_stats()
        loss.backward()
        torch.cuda.synchronize()
        ph["after_backward"] = A(); ph["peak_backward"] = P()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        torch.cuda.reset_peak_memory_stats()
        opt.step()
        torch.cuda.synchronize()
        ph["after_step"] = A(); ph["peak_step"] = P()
        opt.zero_grad(set_to_none=True)
        ph["after_zero_grad"] = A()
        ph["peak"] = max(ph["peak_forward"], ph["peak_backward"], ph["peak_step"])
        ph["loss"] = loss.item()
        if sc:
            ph["saved_MiB"] = {k: v / MiB for k, v in sorted(sc.by.items(), key=lambda kv: -kv[1])}
            sc.remove()
        del loss
        steps.append(ph)
    r["steps"] = steps
    st = opt.state[next(iter(model.parameters()))]
    r["adam_state_dtype"] = str(st["exp_avg"].dtype)
    r["torch_peak_reserved_MiB"] = torch.cuda.max_memory_reserved() / MiB
    del model, opt, x, y
    torch.cuda.empty_cache()
    return r


def enable_ckpt(model):
    """Activation checkpointing: each transformer block keeps only its input; its inside is recomputed in backward."""
    from torch.utils.checkpoint import checkpoint
    for blk in model.blocks:
        f = blk.forward
        blk.forward = (lambda *a, f=f, **k: checkpoint(f, *a, use_reentrant=False, **k))


def ledger():
    C.set_deterministic()
    out = {"device": torch.cuda.get_device_name(), "torch": torch.__version__, "runs": []}
    for size in ["wren", "heron"]:
        for prec in ["fp32", "bf16", "bf16pure"]:
            r = ledger_one(size, prec)
            out["runs"].append(r)
            print(size, prec, round(r["steps"][2]["peak"]), "MiB peak", flush=True)
        r = ledger_one(size, "bf16", ckpt=True)
        out["runs"].append(r)
        print(size, "bf16 ckpt", round(r["steps"][2]["peak"]), flush=True)
    for size in ["wren", "robin", "heron"]:   # parameter counts and shapes for the formulas
        cfg = C.config(size)
        out.setdefault("shapes", {})[size] = {"d": cfg.d_model, "layers": cfg.n_layer, "heads": cfg.n_head,
                                               "params": C.n_params(size)["total"]}
    save("ledger", out)


# ------------------------------------------------------------------------------------------------ fp16 underflow
def grads_in(model, x, y, dtype, scale):
    """One forward and backward with autocast in `dtype`, the loss multiplied by `scale`; returns the logit
    gradient (as autocast stored it) and every parameter's gradient divided back by the scale."""
    store = {}
    model.zero_grad(set_to_none=True)
    with torch.autocast("cuda", dtype=dtype if dtype != torch.float32 else torch.bfloat16, enabled=(dtype != torch.float32)):
        logits = model(x)[0]
    logits.register_hook(lambda g: store.__setitem__("logit_grad", g.detach().clone()))
    loss = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), y.reshape(-1))
    (loss * scale).backward()
    grads = torch.cat([p.grad.detach().float().flatten() / scale for p in model.parameters()])
    return store["logit_grad"], grads, loss.item()


def underflow():
    C.set_deterministic()
    out = {}
    x, y = batch(0)
    for label, maker in [("wren at birth", lambda: C.build("wren", DEV, 0)), ("robin-base", lambda: C.load("robin-base").train())]:
        model = maker()
        ref_lg, ref_g, l32 = grads_in(model, x, y, torch.float32, 1.0)   # autocast fp32: no-op, the reference
        ref_lg = ref_lg.float()
        r = {"loss_fp32": l32}
        absg = ref_lg.abs().flatten()
        r["logit_grad_quantiles"] = {str(q): float(torch.quantile(absg[torch.randperm(absg.numel(), device=DEV)[:2_000_000]], q))
                                     for q in [0.01, 0.1, 0.5, 0.9, 0.99]}
        r["logit_grad_target_median"] = float(ref_lg.reshape(-1, C.VOCAB).gather(1, y.reshape(-1, 1)).abs().median())
        nz_ref = (ref_lg != 0)
        for dt, nm in [(torch.float16, "fp16"), (torch.bfloat16, "bf16")]:
            for scale in [1.0, 2.0 ** 10, 2.0 ** 16]:
                if nm == "bf16" and scale != 1.0:
                    continue
                lg, g, l = grads_in(model, x, y, dt, scale)
                lg = lg.float() / scale
                zero = ((lg == 0) & nz_ref).float().sum().item() / nz_ref.float().sum().item()
                # of the logit-gradient's total length, what share survives
                kept = float(lg.norm() / ref_lg.norm())
                cos = float(F.cosine_similarity(lg.flatten(), ref_lg.flatten(), dim=0))
                gzero = float(((g == 0) & (ref_g != 0)).float().mean())
                gcos = float(F.cosine_similarity(g, ref_g, dim=0))
                gnorm = float(g.norm() / ref_g.norm())
                r[f"{nm}_scale_{int(scale)}"] = {"loss": l, "logit_grad_zeroed": zero, "logit_grad_norm_ratio": kept,
                                                 "logit_grad_cos": cos, "param_grad_zeroed": gzero,
                                                 "param_grad_cos": gcos, "param_grad_norm_ratio": gnorm,
                                                 "any_inf": bool(torch.isinf(g).any())}
                print(label, nm, scale, r[f"{nm}_scale_{int(scale)}"], flush=True)
        out[label] = r
        del model; torch.cuda.empty_cache()
    out["fp16_min_subnormal"] = 2.0 ** -24
    out["fp16_min_normal"] = 2.0 ** -14
    save("underflow", out)


def heldout_fp32(model, batch_=128):
    """As the world's C.heldout_loss (all validation windows, in order) but scored with no autocast: every logit in fp32.
    Round 1: the unscaled fp16 run's logits drift to several hundred, where bf16's gap is 2 to 4, so bf16 scoring adds loss."""
    model.eval(); va = C.load_bin("val"); n = (len(va) - 1) // C.CTX; tot = cnt = 0.0
    with torch.no_grad():
        for b0 in range(0, n, batch_):
            ix = range(b0, min(n, b0 + batch_))
            xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(DEV)
            lg = model(xy[:, :-1])[0].float()
            tot += F.cross_entropy(lg.reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="sum").item(); cnt += xy[:, 1:].numel()
    model.train(); return tot / cnt


# ------------------------------------------------------------------------------------------------ five precisions, 3,000 wren steps
def train_run(prec, steps=3000, size="wren", peak=3e-3, warmup=300, log_every=10, probe_every=250, keep_model=False):
    C.set_deterministic()
    model = C.build(size, DEV, 0)
    if prec == "fp16head32":   # round 2: fp16 autocast everywhere except the output layer, run in fp32 (its logit gradients cannot underflow)
        head = model.lm_head
        def head32(inp, head=head):
            with torch.autocast("cuda", enabled=False):
                return F.linear(inp.float(), head.weight, head.bias)
        head.forward = head32
    if prec == "bf16pure":
        model = model.to(torch.bfloat16)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8,
                            fused=(prec != "bf16pure"))
    adt = {"fp32": None, "bf16": torch.bfloat16, "bf16pure": torch.bfloat16, "fp16": torch.float16,
           "fp16scaled": torch.float16, "fp16head32": torch.float16}[prec]
    scaler = torch.amp.GradScaler("cuda", init_scale=2.0 ** 16) if prec == "fp16scaled" else None
    rows, probes, lprobes, skipped, scales = [], [], [], 0, []
    acc, nacc, t0 = 0.0, 0, time.time()
    for step in range(steps):
        lr = lr_at(step, steps, peak, warmup, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        x, y = batch(step)
        lprobe = step == 0 or (step + 1) % probe_every == 0   # the logit-gradient probe (round 1): at birth and every 250 steps
        if adt is not None:
            with torch.autocast("cuda", dtype=adt):
                out_ = model(x, y)
        else:
            out_ = model(x, y)
        loss = out_[1]
        if lprobe:
            lstore = {}
            lg_ = out_[0]
            lg_.register_hook(lambda g: lstore.__setitem__("g", g.detach().float()))
        probe = (step + 1) % probe_every == 0
        if probe:
            before = [p.detach().clone() for p in model.parameters()]
        if scaler:
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            sc_before = scaler.get_scale()
            scaler.step(opt); scaler.update()
            if scaler.get_scale() < sc_before:
                skipped += 1
            scales.append(sc_before)
        else:
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        if lprobe:   # the gradient that reached the output layer, divided by the loss scale if there is one
            g = lstore["g"] / (sc_before if scaler else 1.0)
            lgv = lg_.detach().float()
            tgt = g.reshape(-1, C.VOCAB).gather(1, y.reshape(-1, 1))
            lprobes.append({"step": step + 1 if step else 0, "row_sum_mean": float(g.sum(-1).mean()), "target_grad_mean": float(tgt.mean()),
                            "zero_frac": float((g == 0).float().mean()), "logit_mean": float(lgv.mean()), "logit_max": float(lgv.max()),
                            "logit_row_std_mean": float(lgv.std(-1).mean())})
            del lstore, lg_, lgv, g
        if probe:
            unchanged = sum(int((p.detach() == b0).sum()) for p, b0 in zip(model.parameters(), before))
            total = sum(p.numel() for p in model.parameters())
            mv = torch.cat([(p.detach().float() - b0.float()).abs().flatten() for p, b0 in zip(model.parameters(), before)])
            w0 = torch.cat([b0.float().abs().flatten() for b0 in before])
            # would this move survive if the weight were stored in bf16? (move under half the bf16 gap at the weight)
            gap = torch.nextafter(w0.bfloat16(), torch.full_like(w0, 1e30).bfloat16()).float() - w0.bfloat16().float()
            lost = float((mv < gap / 2).float().mean())
            probes.append({"step": step + 1, "lr": lr, "unchanged_frac": unchanged / total,
                           "median_move": float(mv.median()), "median_abs_weight": float(w0.median()),
                           "median_move_over_lr": float(mv.median()) / lr, "frac_moves_under_half_bf16_gap": lost})
            del mv, w0, gap
            del before
        opt.zero_grad(set_to_none=True)
        acc += loss.item() if math.isfinite(loss.item()) else float("nan"); nacc += 1
        if (step + 1) % log_every == 0:
            rows.append([step + 1, round(acc / nacc, 4), round(float(gn), 4)])
            acc, nacc = 0.0, 0
    torch.cuda.synchronize()
    wall = time.time() - t0
    if prec == "bf16pure":
        model = model.float()
    r = {"prec": prec, "steps": steps, "peak_lr": peak, "rows": rows, "probes": probes, "wall_s": round(wall, 1),
         "heldout": round(C.heldout_loss(model), 4), "heldout_fp32": round(heldout_fp32(model), 4), "logit_probes": lprobes}
    if scaler:
        r["skipped_steps"] = skipped
        r["scale_every_100"] = scales[::100]
        r["final_scale"] = scaler.get_scale()
    print(prec, "heldout", r["heldout"], "fp32-scored", r["heldout_fp32"], "wall", r["wall_s"], flush=True)
    if keep_model:
        return r, model
    del model, opt; torch.cuda.empty_cache()
    return r


def logit_rounding(model, max_windows=2000, batch_=128):
    """Round 2, mechanism (b): the held-out loss from fp32 logits, from the same logits rounded to fp16, and from them
    recentred (row mean subtracted) before the rounding. If rounding the logits to fp16's spacing were the damage, the
    second number would be well above the first and the third would recover it."""
    model.eval(); va = C.load_bin("val"); n = min((len(va) - 1) // C.CTX, max_windows); tot = {"fp32": 0.0, "fp16": 0.0, "fp16_recentred": 0.0}; cnt = 0; sp = []
    with torch.no_grad():
        for b0 in range(0, n, batch_):
            ix = range(b0, min(n, b0 + batch_))
            xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(DEV)
            lg = model(xy[:, :-1])[0].float(); t = xy[:, 1:].reshape(-1)
            for k, v in [("fp32", lg), ("fp16", lg.half().float()), ("fp16_recentred", (lg - lg.mean(-1, keepdim=True)).half().float())]:
                tot[k] += F.cross_entropy(v.reshape(-1, C.VOCAB), t, reduction="sum").item()
            cnt += t.numel()
            top = lg.max(-1).values.abs().flatten()
            sp.append(float((torch.nextafter(top.half(), torch.full_like(top, 1e4).half()).float() - top.half().float()).median()))
    model.train()
    return {k: v / cnt for k, v in tot.items()} | {"median_fp16_spacing_at_top_logit": float(np.median(sp)), "windows": n}


def r2():
    """Round 2: test the two mechanisms of the unscaled fp16 run: (a) lost signal, by a run whose output layer is fp32
    (no logit underflow, the rest fp16 without a scale); (b) lost resolution, by rescoring the unscaled fp16 model's
    logits rounded to fp16, with and without recentring, beside the scaled fp16 run as control."""
    out = {}
    for prec in ["fp16", "fp16scaled", "fp16head32"]:
        r, model = train_run(prec, keep_model=True)
        r["logit_rounding"] = logit_rounding(model)
        print(prec, r["logit_rounding"], flush=True)
        out[prec] = {k: r[k] for k in ["heldout", "heldout_fp32", "logit_probes", "logit_rounding", "rows"]}
        del model; torch.cuda.empty_cache()
    save("r2", out)


def out_rows(model, max_windows=500):
    """Round 4: the output layer's rows (tied with the token embedding) after a run: their mean norm, the norm of their
    mean (the component every row shares) as a share of it, the hidden states fed to the output layer, and how the rows'
    norms and each word's mean logit follow the word's frequency as a target on held-out text."""
    W = model.lm_head.weight.detach().float()
    norms = W.norm(dim=1)
    va = C.load_bin("val"); n = min((len(va) - 1) // C.CTX, max_windows)
    xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(n)])).to(DEV)
    cnt = torch.bincount(xy[:, 1:].reshape(-1), minlength=C.VOCAB).float()
    hs, lsum = [], torch.zeros(C.VOCAB, device=DEV); m = 0
    store = {}
    hk = model.lm_head.register_forward_hook(lambda mod, inp, out: store.__setitem__("h", inp[0].detach().float()))
    model.eval()
    with torch.no_grad():
        for b0 in range(0, n, 64):
            lg = model(xy[b0:b0 + 64, :-1])[0].float()
            hs.append(store["h"].norm(dim=-1).mean().item()); lsum += lg.reshape(-1, C.VOCAB).sum(0); m += lg.shape[0] * lg.shape[1]
    hk.remove(); model.train()
    seen = cnt > 0
    lf = torch.log(cnt[seen]); 
    def corr(a, b):
        a = a - a.mean(); b = b - b.mean(); return float((a * b).sum() / (a.norm() * b.norm()))
    mean_logit = lsum / m
    top = torch.topk(cnt, 20).indices
    return {"row_norm_mean": float(norms.mean()), "mean_row_norm_share": float(W.mean(0).norm() / norms.mean()),
            "h_norm_mean": float(np.mean(hs)), "corr_logfreq_rownorm": corr(lf, norms[seen]),
            "corr_logfreq_meanlogit": corr(lf, mean_logit[seen]),
            "top20_row_norm_mean": float(norms[top].mean()), "rare_row_norm_mean": float(norms[(cnt > 0) & (cnt <= 2)].mean()),
            "windows": n}


def r4():
    """Round 4: what the unscaled fp16 run does to the output layer's rows, against the scaled control."""
    out = {}
    for prec in ["fp16", "fp16scaled"]:
        r, model = train_run(prec, keep_model=True)
        out[prec] = out_rows(model)
        print(prec, out[prec], flush=True)
        del model; torch.cuda.empty_cache()
    save("r4", out)


def h_common(model, max_windows=500):
    """Round 5: how much the hidden states fed to the output layer share one direction: the length of their mean vector
    as a share of their mean length, and the cosine between that mean and the mean of the output layer's rows."""
    W = model.lm_head.weight.detach().float()
    va = C.load_bin("val"); n = min((len(va) - 1) // C.CTX, max_windows)
    xy = torch.from_numpy(np.stack([va[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in range(n)])).to(DEV)
    store = {}; hsum = None; nsum = 0.0; m = 0
    hk = model.lm_head.register_forward_hook(lambda mod, inp, out: store.__setitem__("h", inp[0].detach().float()))
    model.eval()
    with torch.no_grad():
        for b0 in range(0, n, 64):
            model(xy[b0:b0 + 64, :-1]); h = store["h"].reshape(-1, store["h"].shape[-1])
            hsum = h.sum(0) if hsum is None else hsum + h.sum(0); nsum += h.norm(dim=1).sum().item(); m += h.shape[0]
    hk.remove(); model.train()
    hm = hsum / m; wm = W.mean(0)
    return {"h_mean_share": float(hm.norm() / (nsum / m)), "h_norm_mean": nsum / m,
            "cos_rowmean_hmean": float((hm @ wm) / (hm.norm() * wm.norm()))}


def r5():
    """Round 5: the hidden states' shared direction after the unscaled and the scaled fp16 runs."""
    out = {}
    for prec in ["fp16", "fp16scaled"]:
        r, model = train_run(prec, keep_model=True)
        out[prec] = h_common(model); out[prec].update(out_rows(model))
        print(prec, out[prec], flush=True)
        del model; torch.cuda.empty_cache()
    save("r5", out)


def r6(n=30, warm=5, b=64):
    """Final polish: heron's world step (bf16 autocast, fused AdamW, batch 64) timed piece by piece with CUDA events:
    the blocks' forward, the head's forward (final norm, output layer, loss), the head's backward, the blocks' backward
    (tensor hooks on the blocks' output and input mark where the gradient arrives), and the clip plus optimiser step;
    then the same step with every block checkpointed, timing its blocks' backward (which includes the recomputation)."""
    out = {}
    for ckpt in [False, True]:
        C.set_deterministic()
        model = C.build("heron", DEV, 0)
        if ckpt:
            enable_ckpt(model)
        opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-4, betas=(0.9, 0.95), eps=1e-8, fused=True)
        ev = {}
        def mark(k):
            e = torch.cuda.Event(enable_timing=True); e.record(); ev[k] = e
        phase = {"fwd": True}   # checkpointing reruns the blocks' forward in backward: mark only the first pass
        def pre(mod, args):
            if not phase["fwd"]:
                return
            mark("blocks_start"); args[0].register_hook(lambda g: mark("bwd_blocks_end"))
        def post(mod, args, outp):
            if not phase["fwd"]:
                return
            mark("blocks_end"); outp[0].register_hook(lambda g: mark("bwd_head_end"))
        h1 = model.blocks[0].register_forward_pre_hook(pre); h2 = model.blocks[-1].register_forward_hook(post)
        rows = []
        for s_ in range(warm + n):
            x, y = batch(s_, b)
            torch.cuda.synchronize(); mark("start"); phase["fwd"] = True
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = model(x, y)[1]
            mark("fwd_end"); phase["fwd"] = False
            loss.backward(); mark("bwd_end")
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True); mark("opt_end")
            torch.cuda.synchronize()
            t = lambda a, c: ev[a].elapsed_time(ev[c])
            if s_ >= warm:
                rows.append({"embed_ms": t("start", "blocks_start"), "fwd_blocks_ms": t("blocks_start", "blocks_end"),
                             "fwd_head_ms": t("blocks_end", "fwd_end"), "bwd_head_ms": t("fwd_end", "bwd_head_end"),
                             "bwd_blocks_ms": t("bwd_head_end", "bwd_blocks_end"), "bwd_embed_ms": t("bwd_blocks_end", "bwd_end"),
                             "opt_ms": t("bwd_end", "opt_end"), "step_ms": t("start", "opt_end")})
        h1.remove(); h2.remove()
        med = {k: float(np.median([r[k] for r in rows])) for k in rows[0]}
        out["ckpt" if ckpt else "plain"] = med
        print("ckpt" if ckpt else "plain", med, flush=True)
        del model, opt; torch.cuda.empty_cache()
    save("r6", out)


def runs():
    precs = sys.argv[2:] or ["fp32", "bf16", "bf16pure", "fp16", "fp16scaled"]
    path = os.path.join(OUT, "runs.json")
    out = json.load(open(path)) if os.path.exists(path) else {"runs": {}}
    out["about"] = "wren, 3,000 steps of 64 x 256 tokens (49,152,000 tokens), peak lr 3e-3, warmup 300, cosine to 10%, the world's AdamW and clipping, seed 0; held-out loss on all of TinyStories validation, scored in bf16 autocast (the world's heldout_loss) and in fp32 (heldout_fp32)"
    for p in precs:
        out["runs"][p] = train_run(p)
        save("runs", out)


# ------------------------------------------------------------------------------------------------ heron: memory against batch
def batch_sweep():
    C.set_deterministic()
    out = {"device": torch.cuda.get_device_name(), "total_MiB": torch.cuda.get_device_properties(0).total_memory / MiB, "rows": []}
    for prec, ck in [("fp32", False), ("bf16", False), ("bf16", True)]:
        for b in [8, 16, 32, 64, 128, 256]:
            try:
                r = ledger_one("heron", prec, b=b, ckpt=ck, count=False)
                row = {"prec": prec, "ckpt": ck, "batch": b, "peak_MiB": r["steps"][2]["peak"],
                       "static_MiB": r["steps"][2]["start"], "oom": False}
            except torch.OutOfMemoryError:
                row = {"prec": prec, "ckpt": ck, "batch": b, "oom": True}
            torch.cuda.empty_cache()
            out["rows"].append(row)
            print(row, flush=True)
            if row["oom"]:
                break
    # time per step for heron at batch 64, with and without checkpointing (bf16)
    for ck in [False, True]:
        out.setdefault("time", []).append(step_time("heron", "bf16", 64, ckpt=ck, n=12))
    save("batch", out)


# ------------------------------------------------------------------------------------------------ speed
def step_time(size, prec, b=64, ckpt=False, compile_=False, fused=True, foreach=None, n=30, warm=5, tf32=False):
    C.set_deterministic()
    torch.backends.cuda.matmul.allow_tf32 = tf32
    model = C.build(size, DEV, 0)
    if ckpt:
        enable_ckpt(model)
    kw = {"fused": True} if fused else {"foreach": foreach}
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=1e-4, betas=(0.9, 0.95), eps=1e-8, **kw)
    fwd = torch.compile(model) if compile_ else model
    amp = torch.autocast("cuda", dtype=torch.bfloat16, enabled=(prec == "bf16"))
    t_compile = None
    times, opt_times = [], []
    torch.cuda.reset_peak_memory_stats()
    for s in range(warm + n):
        x, y = batch(s, b)
        torch.cuda.synchronize(); t = time.time()
        with amp:
            loss = fwd(x, y)[1]
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        torch.cuda.synchronize(); t1 = time.time()
        opt.step(); opt.zero_grad(set_to_none=True)
        torch.cuda.synchronize(); t2 = time.time()
        if s == 0 and compile_:
            t_compile = t2 - t
        if s >= warm:
            times.append(t2 - t); opt_times.append(t2 - t1)
    med = float(np.median(times))
    r = {"size": size, "prec": prec, "batch": b, "ckpt": ckpt, "compile": compile_, "fused": fused, "foreach": foreach,
         "tf32": tf32, "step_s": med, "opt_s": float(np.median(opt_times)), "tok_per_s": b * C.CTX / med,
         "peak_MiB": torch.cuda.max_memory_allocated() / MiB, "first_step_s": t_compile}
    torch.backends.cuda.matmul.allow_tf32 = False
    print(r, flush=True)
    del model, opt, fwd; torch.cuda.empty_cache()
    if compile_:
        torch._dynamo.reset()
    return r


def flops_per_step(size, b=64):
    from torch.utils.flop_counter import FlopCounterMode
    model = C.build(size, DEV, 0)
    x, y = batch(0, b)
    fc = FlopCounterMode(display=False)
    with fc:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(x, y)[1]
        loss.backward()
    f = fc.get_total_flops()
    del model; torch.cuda.empty_cache()
    return f


def matmul_peak(dtype, tf32=False, n=8192, reps=20):
    torch.backends.cuda.matmul.allow_tf32 = tf32
    a = torch.randn(n, n, device=DEV, dtype=dtype); b = torch.randn(n, n, device=DEV, dtype=dtype)
    for _ in range(3):
        a @ b
    torch.cuda.synchronize(); t = time.time()
    for _ in range(reps):
        a @ b
    torch.cuda.synchronize()
    s = (time.time() - t) / reps
    torch.backends.cuda.matmul.allow_tf32 = False
    del a, b; torch.cuda.empty_cache()
    return 2 * n ** 3 / s / 1e12


def speed():
    out = {"device": torch.cuda.get_device_name(), "torch": torch.__version__,
           "published_peak_tflops": {"bf16_fp32acc": 209.5, "tf32": 104.8, "fp32": 104.8,
                                      "source": "NVIDIA RTX Blackwell GPU architecture whitepaper (via the knowledge base's GPU architecture page)"}}
    out["matmul_tflops"] = {"bf16": matmul_peak(torch.bfloat16), "fp32": matmul_peak(torch.float32),
                            "tf32": matmul_peak(torch.float32, tf32=True), "fp16": matmul_peak(torch.float16)}
    print(out["matmul_tflops"], flush=True)
    out["flops_per_step"] = {s: flops_per_step(s) for s in ["wren", "robin", "heron"]}
    rows = []
    for size in ["wren", "robin", "heron"]:
        rows.append(step_time(size, "fp32"))
        rows.append(step_time(size, "fp32", tf32=True))
        rows.append(step_time(size, "bf16"))
        rows.append(step_time(size, "bf16", compile_=True))
    for size in ["wren", "heron"]:   # the optimizer step: fused, foreach (PyTorch's default), one weight tensor at a time
        rows.append(step_time(size, "bf16", fused=False, foreach=True))
        rows.append(step_time(size, "bf16", fused=False, foreach=False))
    out["rows"] = rows
    save("speed", out)


def r1extra():
    """Round 1: SM clock under a long bf16 matmul load (nvidia-smi), and MFU against the batch for wren and heron."""
    import subprocess, threading
    out = {"device": torch.cuda.get_device_name()}
    dev_idx = os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")[0]
    clocks = []
    def poll():
        for _ in range(16):
            time.sleep(0.5)
            q = subprocess.run(["nvidia-smi", "-i", dev_idx, "--query-gpu=clocks.sm,clocks.max.sm,temperature.gpu,power.draw",
                                "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
            clocks.append(q)
    th = threading.Thread(target=poll); th.start()
    a = torch.randn(8192, 8192, device=DEV, dtype=torch.bfloat16); b = torch.randn(8192, 8192, device=DEV, dtype=torch.bfloat16)
    t = time.time(); k = 0
    while time.time() - t < 9:
        a @ b; k += 1
    torch.cuda.synchronize(); dt = time.time() - t; th.join()
    out["matmul_load"] = {"tflops": 2 * 8192 ** 3 * k / dt / 1e12, "seconds": dt, "nvidia_smi_sm_maxsm_temp_power": clocks}
    print(out["matmul_load"], flush=True)
    del a, b; torch.cuda.empty_cache()
    out["flops_per_token"] = {}
    rows = []
    for size, bs in [("wren", [8, 16, 32, 64, 128]), ("heron", [8, 16, 32, 64])]:
        out["flops_per_token"][size] = flops_per_step(size, 8) / (8 * C.CTX)
        for b_ in bs:
            rows.append(step_time(size, "bf16", b=b_))
    out["batch_rows"] = rows
    save("r1extra", out)


if __name__ == "__main__":
    {"formats": formats, "ledger": ledger, "underflow": underflow, "runs": runs, "batch": batch_sweep,
     "speed": speed, "r1extra": r1extra, "r2": r2, "r4": r4, "r5": r5, "r6": r6}[sys.argv[1]]()
