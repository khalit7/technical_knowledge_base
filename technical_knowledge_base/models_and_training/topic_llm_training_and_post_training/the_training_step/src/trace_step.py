"""trace_step.py: lesson 1's numbers. One real training step of wren, traced tensor by tensor, plus the small runs
the lesson quotes. Every number on the page's Reading and Advanced tabs that is not from the world's numbers.json
comes from out/trace.json, written here.

Run from this folder (GPU, under the bench lock):
  sh ../../src/world/gpu.sh l1 $P trace_step.py            # P = the world's venv python (src/world/README.md)
  sh ../../src/world/gpu.sh l1 $P trace_step.py --runs     # the 1,000-step runs instead (warmup, document mask)

The step is exactly the world's pretrain.py step (its lr_at and param_groups are imported, the model is built by
common.build with seed 0, the batch is window perm[0:64] of the seed-0 shuffle): AdamW (0.9, 0.95), eps 1e-8,
weight decay 0.1 on matrices, clipping at 1.0, bf16 autocast, peak learning rate 3e-3 for wren, 300 warmup steps.
"""
import argparse, json, math, os, sys, time

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C          # noqa: E402
import pretrain as PT       # noqa: E402  (lr_at, param_groups: the world's own step)

OUT = os.path.join(HERE, "out")
DEV = "cuda"
B, T = 64, C.CTX
PEAK, WARM = 3e-3, 300
EOT = C.EOT


def r(x, d=6):
    return float(f"{float(x):.{d}g}")


def tok_pieces(ids):
    tk = C.tokenizer()
    out = []
    for i in ids:
        i = int(i)
        if i == EOT:
            out.append({"t": "<|endoftext|>", "id": 0})
        else:
            out.append({"t": tk.decode([i]), "id": i})
    return out


def batch_for(step, perm, tr):
    ix = perm[step * B:(step + 1) * B]
    return torch.from_numpy(np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in ix])).to(DEV)


# ------------------------------------------------------------------------------------- the document mask
_SDPA = F.scaled_dot_product_attention
DOCMASK = {"m": None}


def sdpa_docmask(q, k, v, attn_mask=None, dropout_p=0.0, is_causal=False, scale=None, **kw):
    m = DOCMASK["m"]
    if m is not None and is_causal and attn_mask is None and q.shape[-2] == m.shape[-1] == k.shape[-2]:
        return _SDPA(q, k, v, attn_mask=m, dropout_p=dropout_p, is_causal=False, scale=scale)
    return _SDPA(q, k, v, attn_mask=attn_mask, dropout_p=dropout_p, is_causal=is_causal, scale=scale, **kw)


F.scaled_dot_product_attention = sdpa_docmask   # tiny_gpt calls F.scaled_dot_product_attention at run time


def doc_mask(x):
    """(B,1,T,T) bool: causal, and only within the same story. A story starts at its <|endoftext|>."""
    doc = torch.cumsum((x == EOT).long(), 1)
    same = doc[:, :, None] == doc[:, None, :]
    causal = torch.ones(x.shape[1], x.shape[1], dtype=torch.bool, device=x.device).tril()
    return (same & causal)[:, None]


# ------------------------------------------------------------------------------------- helpers
def group_of(name):
    if name.startswith("wte"):
        return "token embedding (also the output layer)"
    if name.startswith("wpe"):
        return "position embedding"
    if ".mix." in name:
        return "attention"
    if ".ffn." in name:
        return "MLP"
    return "LayerNorm gains"


def grad_norms(model):
    groups, blocks, tot = {}, {}, 0.0
    for n, p in model.named_parameters():
        s = float(p.grad.float().pow(2).sum())
        tot += s
        g = group_of(n)
        groups[g] = groups.get(g, 0.0) + s
        if n.startswith("blocks."):
            b = int(n.split(".")[1])
            blocks[b] = blocks.get(b, 0.0) + s
    return math.sqrt(tot), {k: r(math.sqrt(v), 4) for k, v in groups.items()}, [r(math.sqrt(blocks[i]), 4) for i in sorted(blocks)]


@torch.no_grad()
def heldout(model, mask, n_max=None):
    model.eval()
    va = C.load_bin("val")
    n = (len(va) - 1) // T
    if n_max:
        n = min(n, n_max)
    tot, cnt = 0.0, 0
    for b0 in range(0, n, 128):
        xy = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(b0, min(n, b0 + 128))])).to(DEV)
        DOCMASK["m"] = doc_mask(xy[:, :-1]) if mask else None
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(xy[:, :-1])[0]
        tot += F.cross_entropy(lg.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="sum").item()
        cnt += xy[:, 1:].numel()
    DOCMASK["m"] = None
    model.train()
    return tot / cnt


def run(steps, peak, warmup, seed=0, mask=False, log_every=1):
    """A short wren run with the world's step; returns per-step loss, grad norm, lr, and held-out losses."""
    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // T
    perm = np.random.default_rng(seed).permutation(n_win)
    model = C.build("wren", DEV, seed)
    opt = torch.optim.AdamW(PT.param_groups(model, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    rows = []
    t0 = time.time()
    for step in range(steps):
        lr = PT.lr_at(step, steps, peak, warmup, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        xy = batch_for(step, perm, tr)
        DOCMASK["m"] = doc_mask(xy[:, :-1]) if mask else None
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(xy[:, :-1], xy[:, 1:])[1]
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        rows.append([step + 1, r(loss.item(), 5), r(gn.item(), 4), r(lr, 4)])
    DOCMASK["m"] = None
    out = {"steps": steps, "peak": peak, "warmup": warmup, "seed": seed, "doc_mask": mask, "rows": rows,
           "heldout_plain": r(heldout(model, False), 5), "heldout_docmask": r(heldout(model, True), 5),
           "wall_s": round(time.time() - t0, 1)}
    print("run", peak, warmup, seed, mask, out["heldout_plain"], out["heldout_docmask"], out["wall_s"], "s", flush=True)
    return out


# ------------------------------------------------------------------------------------- the traced step
def trace():
    C.set_deterministic()
    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // T
    perm = np.random.default_rng(0).permutation(n_win)
    res = {"model": "wren", "params": C.n_params("wren"), "B": B, "T": T, "peak_lr": PEAK, "warmup": WARM,
           "betas": [0.9, 0.95], "eps": 1e-8, "weight_decay": 0.1, "clip": 1.0, "windows_total": int(n_win)}

    # ---- the data: stories, packing, padding
    eot = np.flatnonzero(np.asarray(tr) == EOT)
    lens = np.diff(np.append(eot, len(tr)))           # each story with its leading <|endoftext|>
    pad = np.minimum(lens, T)
    res["stories"] = {"n": int(len(lens)), "mean_len": r(lens.mean(), 4), "median_len": int(np.median(lens)),
                      "p10": int(np.percentile(lens, 10)), "p90": int(np.percentile(lens, 90)), "max": int(lens.max()),
                      "min": int(lens.min()), "frac_over_T": r((lens > T).mean(), 3),
                      "pad_waste_frac": r(1 - pad.sum() / (len(lens) * T), 3),
                      "truncated_frac": r(np.maximum(lens - T, 0).sum() / lens.sum(), 3)}

    xy = batch_for(0, perm, tr)
    x, y = xy[:, :-1], xy[:, 1:]
    xn = x.cpu().numpy()
    res["batch_windows"] = [int(i) for i in perm[:B]]
    w0 = xy[0].cpu().numpy()
    res["window0_tokens"] = tok_pieces(w0[:257])
    res["window0_text"] = C.decode(list(w0), show_special=True)
    starts = [[int(j) for j in np.flatnonzero(row == EOT)] for row in xn]
    res["eot_positions"] = starts
    # a target crosses a story boundary when its visible context holds tokens of an earlier story
    cross = 0
    for row in xn:
        e = np.flatnonzero(row == EOT)
        e = e[e > 0]
        if len(e):
            cross += T - e[0]
    res["batch_boundaries"] = int(sum(len(s) for s in starts))
    res["batch_frac_context_crosses"] = r(cross / (B * T), 3)
    res["batch_windows_with_boundary"] = int(sum(1 for s in starts if any(j > 0 for j in s)) + sum(1 for s in starts if s == [0]))

    # ---- the model and the forward pass, shapes recorded
    model = C.build("wren", DEV, 0)
    groups = PT.param_groups(model, 0.1)
    shapes = {"ids": list(x.shape), "targets": list(y.shape)}
    rec = {}
    hooks = [model.wte.register_forward_hook(lambda m, i, o: rec.update(token_embedding=list(o.shape)) if "token_embedding" not in rec else None),
             model.blocks[0].register_forward_hook(lambda m, i, o: rec.update(block_out=list(o[0].shape)) if "block_out" not in rec else None),
             model.lm_head.register_forward_hook(lambda m, i, o: rec.update(logits=list(o.shape)) if "logits" not in rec else None)]
    with torch.autocast("cuda", dtype=torch.bfloat16):
        logits, loss = model(x, y)[:2]
    for h in hooks:
        h.remove()
    shapes.update(rec)
    res["shapes"] = shapes
    res["loss_init"] = r(loss.item(), 6)
    res["ln_V"] = {"ln4096": r(math.log(4096), 6), "ln4160": r(math.log(4160), 6)}
    lp = F.log_softmax(logits.float(), -1)
    per = -lp.gather(-1, y[..., None])[..., 0]
    res["per_position_loss"] = {"min": r(per.min().item(), 4), "max": r(per.max().item(), 4), "mean": r(per.mean().item(), 6)}
    with torch.no_grad():
        with torch.autocast("cuda", dtype=torch.float32, enabled=False):
            l32 = model(x, y)[1].item()
    res["loss_init_fp32"] = r(l32, 6)
    res["logit_std_init"] = r(logits.float().std().item(), 4)

    # the example position: window 0, the first position after a few tokens of a story (chosen in pick())
    pos = pick(w0)
    pr = lp[0, pos].exp()
    tgt = int(y[0, pos])
    top = pr.topk(5)
    res["example"] = {"window": 0, "pos": pos, "context": C.decode(list(w0[max(0, pos - 11):pos + 1]), show_special=True),
                      "context_ids": [int(i) for i in w0[max(0, pos - 11):pos + 1]],
                      "target": C.tokenizer().decode([tgt]), "target_id": tgt,
                      "p_target_init": r(pr[tgt].item(), 4), "loss_init": r(-math.log(pr[tgt].item()), 4),
                      "top5_init": [[C.tokenizer().decode([int(i)]), r(p, 4)] for p, i in zip(top.values.tolist(), top.indices.tolist())],
                      "grad_logit_target": r((pr[tgt].item() - 1) / (B * T), 4),
                      "grad_logit_other_max": r(pr.max().item() / (B * T), 4)}
    # the same position under robin-base (trained) for contrast
    rb = C.load("robin-base", DEV)
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        lr_ = F.log_softmax(rb(x[:1])[0].float(), -1)[0, pos]
    p2 = lr_.exp()
    top2 = p2.topk(5)
    res["example"]["p_target_robin_base"] = r(p2[tgt].item(), 4)
    res["example"]["loss_robin_base"] = r(-lr_[tgt].item(), 4)
    res["example"]["top5_robin_base"] = [[C.tokenizer().decode([int(i)]), r(p, 4)] for p, i in zip(top2.values.tolist(), top2.indices.tolist())]
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        res["robin_base_loss_on_batch"] = r(rb(x, y)[1].item(), 5)
    del rb; torch.cuda.empty_cache()

    # ---- backward
    loss.backward()
    gn, gg, gb = grad_norms(model)
    res["grad_norm_before_clip"] = r(gn, 5)
    res["grad_norm_by_group"] = gg
    res["grad_norm_by_block"] = gb
    res["grad_shape_equals_weight"] = all(p.grad.shape == p.shape for p in model.parameters())
    res["n_grad_numbers"] = int(sum(p.grad.numel() for p in model.parameters()))
    # tied embedding: its gradient from the input lookup and from the output layer, separately
    res["tied"] = tied_split(model, x, y)

    # ---- clipping
    before = {n: p.grad.clone() for n, p in model.named_parameters()}
    ret = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    after = math.sqrt(sum(float(p.grad.float().pow(2).sum()) for p in model.parameters()))
    scale = min(1.0, 1.0 / (gn + 1e-6))
    res["clip"] = {"returned": r(ret.item(), 5), "norm_after": r(after, 5), "scale": r(scale, 5),
                   "direction_cosine": r(cos_all(before, model), 7)}

    # ---- AdamW on one weight: the first number of the token embedding row of " dog"
    dog = C.encode(" dog")
    assert len(dog) == 1, dog
    res["dog_id"] = dog[0]
    w = model.wte.weight
    lr1 = PT.lr_at(0, 1000, PEAK, WARM, "cosine")
    opt = torch.optim.AdamW(groups, lr=lr1, betas=(0.9, 0.95), eps=1e-8, fused=True)
    theta0 = w[dog[0], 0].item()
    g1 = w.grad[dog[0], 0].item()
    snap = {n: p.detach().clone() for n, p in model.named_parameters()}
    grads = {n: p.grad.detach().clone() for n, p in model.named_parameters()}
    opt.step()
    st = opt.state[w]
    m1, v1 = st["exp_avg"][dog[0], 0].item(), st["exp_avg_sq"][dog[0], 0].item()
    theta1 = w[dog[0], 0].item()
    # by hand, the same formulas
    b1, b2, eps, wd = 0.9, 0.95, 1e-8, 0.1
    mh, vh = m1 / (1 - b1), v1 / (1 - b2)
    th_hand = theta0 * (1 - lr1 * wd) - lr1 * mh / (math.sqrt(vh) + eps)
    res["adam_step1"] = {"lr": r(lr1, 5), "theta0": r(theta0, 7), "g": r(g1, 6), "m": r(m1, 6), "v": r(v1, 6),
                         "m_hat": r(mh, 6), "v_hat": r(vh, 6), "adam_move": r(-lr1 * mh / (math.sqrt(vh) + eps), 6),
                         "decay_move": r(-lr1 * wd * theta0, 6), "theta1": r(theta1, 7), "theta1_by_hand": r(th_hand, 7)}
    # every weight's first move: Adam's first step is lr * g/(|g|+eps), about lr for every weight
    moves = []
    for n, p in model.named_parameters():
        d = (p.detach() - snap[n] * (1 - lr1 * (wd if p.dim() >= 2 else 0))).abs().flatten()
        moves.append(d)
    mv = torch.cat(moves).float()
    ga = torch.cat([g.float().abs().flatten() for g in grads.values()])
    far = (mv - lr1).abs() >= 0.01 * lr1
    res["first_move_small_grad"] = {"frac_abs_g_below_1e-6": r((ga < 1e-6).float().mean().item(), 4),
                                    "frac_of_far_with_abs_g_below_1e-6": r((ga[far] < 1e-6).float().mean().item(), 4)}
    res["first_move"] = {"median": r(mv.median().item(), 4), "frac_within_1pct_of_lr": r(((mv - lr1).abs() < 0.01 * lr1).float().mean().item(), 4),
                         "max": r(mv.max().item(), 4)}
    # a manual AdamW over all weights reproduces torch's (max difference)
    md = 0.0
    for n, p in model.named_parameters():
        g = grads[n].float(); dec = wd if p.dim() >= 2 else 0.0
        mm, vv = (1 - b1) * g, (1 - b2) * g * g
        new = snap[n] * (1 - lr1 * dec) - lr1 * (mm / (1 - b1)) / ((vv / (1 - b2)).sqrt() + eps)
        md = max(md, (new - p.detach()).abs().max().item())
    res["manual_adamw_max_diff"] = r(md, 3)
    # size of weights: typical magnitude at init
    allw = torch.cat([p.detach().abs().flatten() for p in model.parameters() if p.dim() >= 2]).float()
    res["weight_abs_median_init"] = r(allw.median().item(), 4)
    res["weight_init_std"] = 0.02

    # loss on the same batch after the step
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        res["loss_after_step1_same_batch"] = r(model(x, y)[1].item(), 6)
        x2 = batch_for(1, perm, tr)
        res["loss_next_batch_after_step1"] = r(model(x2[:, :-1], x2[:, 1:])[1].item(), 6)
    # the same first step without warmup (lr 3e-3 at step 1), from the same start
    m2 = C.build("wren", DEV, 0)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        l0 = m2(x, y)[1]
    l0.backward()
    torch.nn.utils.clip_grad_norm_(m2.parameters(), 1.0)
    o2 = torch.optim.AdamW(PT.param_groups(m2, 0.1), lr=PEAK, betas=(0.9, 0.95), eps=1e-8, fused=True)
    o2.step()
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
        res["loss_after_step1_no_warmup_same_batch"] = r(m2(x, y)[1].item(), 6)
        res["loss_next_batch_after_step1_no_warmup"] = r(m2(x2[:, :-1], x2[:, 1:])[1].item(), 6)
    del m2, o2

    # ---- the dog weight over the first 60 steps of the warmup run (g after clipping, m, sqrt v, move)
    res["dog_trace"] = dog_trace(60, dog[0])

    # ---- gradient accumulation: 64 at once against 4 micro-batches of 16
    res["accumulation"] = accumulation(x, y)

    # ---- FLOPs of one step, counted by PyTorch, against 6N per token
    res["flops"] = flops(x, y)

    # ---- timing (rough): forward, backward, optimiser step
    res["timing_ms"] = timing(x, y)
    return res


def pick(w0):
    """The example position: the 12th token of the first story that starts in window 0, so the context is a
    story's own opening (falls back to position 11)."""
    e = [int(j) for j in np.flatnonzero(w0[:-1] == EOT)]
    for j in e:
        if j + 12 < T - 1:
            return j + 11
    return 11


def cos_all(before, model):
    num = sum(float((before[n].float() * p.grad.float()).sum()) for n, p in model.named_parameters())
    a = math.sqrt(sum(float(before[n].float().pow(2).sum()) for n in before))
    b = math.sqrt(sum(float(p.grad.float().pow(2).sum()) for p in model.parameters()))
    return num / (a * b)


def tied_split(model, x, y):
    """The token embedding is used twice (input lookup and output layer). Split its gradient by use, on a copy."""
    m = C.build("wren", DEV, 0)
    m.load_state_dict(model.state_dict())
    # untie: give the output layer its own copy of the same numbers
    m.lm_head.weight = torch.nn.Parameter(m.wte.weight.detach().clone())
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = m(x, y)[1]
    loss.backward()
    gi, go = m.wte.weight.grad.float(), m.lm_head.weight.grad.float()
    tot = (gi + go).norm().item()
    ok = (gi + go - model.wte.weight.grad.float()).abs().max().item()
    rows_in = int((gi.abs().sum(1) > 0).sum())
    rows_out = int((go.abs().sum(1) > 0).sum())
    del m
    return {"norm_input_use": r(gi.norm().item(), 4), "norm_output_use": r(go.norm().item(), 4), "norm_sum": r(tot, 4),
            "max_diff_vs_tied": r(ok, 3), "rows_touched_input": rows_in, "rows_touched_output": rows_out}


def dog_trace(steps, dog):
    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // T
    perm = np.random.default_rng(0).permutation(n_win)
    model = C.build("wren", DEV, 0)
    opt = torch.optim.AdamW(PT.param_groups(model, 0.1), lr=PEAK, betas=(0.9, 0.95), eps=1e-8, fused=True)
    w = model.wte.weight
    rows = []
    for step in range(steps):
        lr = PT.lr_at(step, 1000, PEAK, WARM, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        xy = batch_for(step, perm, tr)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(xy[:, :-1], xy[:, 1:])[1]
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        th0 = w[dog, 0].item(); g = w.grad[dog, 0].item()
        opt.step()
        st = opt.state[w]
        m, v = st["exp_avg"][dog, 0].item(), st["exp_avg_sq"][dog, 0].item()
        k = step + 1
        rows.append({"step": k, "lr": r(lr, 4), "g": r(g, 4), "m_hat": r(m / (1 - 0.9 ** k), 4),
                     "sqrt_v_hat": r(math.sqrt(v / (1 - 0.95 ** k)), 4), "move": r(w[dog, 0].item() - th0, 4),
                     "move_over_lr": r((w[dog, 0].item() - th0) / lr, 4), "loss": r(loss.item(), 5), "grad_norm": r(gn.item(), 4)})
        opt.zero_grad(set_to_none=True)
    return rows


def accumulation(x, y):
    out = {}
    for name, amp in (("fp32", False), ("bf16", True)):
        m = C.build("wren", DEV, 0)
        ac = torch.autocast("cuda", dtype=torch.bfloat16, enabled=amp)
        with ac:
            loss = m(x, y)[1]
        loss.backward()
        full = torch.cat([p.grad.flatten().float() for p in m.parameters()])
        m.zero_grad(set_to_none=True)
        tot_loss = 0.0
        for k in range(4):
            with ac:
                lk = m(x[k * 16:(k + 1) * 16], y[k * 16:(k + 1) * 16])[1] / 4
            lk.backward()
            tot_loss += lk.item()
        acc = torch.cat([p.grad.flatten().float() for p in m.parameters()])
        m.zero_grad(set_to_none=True)
        for k in range(4):
            with ac:
                lk = m(x[k * 16:(k + 1) * 16], y[k * 16:(k + 1) * 16])[1]
            lk.backward()
        nodiv = torch.cat([p.grad.flatten().float() for p in m.parameters()])
        out[name] = {"full_norm": r(full.norm().item(), 6), "accum_norm": r(acc.norm().item(), 6),
                     "max_abs_diff": r((full - acc).abs().max().item(), 3),
                     "rel_diff": r(((full - acc).norm() / full.norm()).item(), 3),
                     "loss_full": r(loss.item(), 6), "loss_accum_sum": r(tot_loss, 6),
                     "no_divide_norm": r(nodiv.norm().item(), 6), "no_divide_ratio": r((nodiv.norm() / full.norm()).item(), 5)}
        del m
    # micro-batch memory (rough): peak memory of one forward and backward at 64 and at 16 windows
    for bs in (64, 16):
        m = C.build("wren", DEV, 0)
        torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
        base = torch.cuda.memory_allocated()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            l = m(x[:bs], y[:bs])[1]
        l.backward()
        torch.cuda.synchronize()
        out[f"peak_extra_mb_{bs}"] = r((torch.cuda.max_memory_allocated() - base) / 2 ** 20, 4)
        del m, l; torch.cuda.empty_cache()
    return out


def flops(x, y):
    from torch.utils.flop_counter import FlopCounterMode
    m = C.build("wren", DEV, 0)
    pc = C.n_params("wren")
    with FlopCounterMode(display=False) as fc:
        loss = m(x, y)[1]
    fwd = fc.get_total_flops()
    with FlopCounterMode(display=False) as fc2:
        loss.backward()
    bwd = fc2.get_total_flops()
    tokens = B * T
    N = pc["total"]
    # the matrices a token's numbers pass through: every linear layer plus the output layer (the tied embedding
    # used as a matrix); the input lookup and the position table are additions, not multiplications
    n_mat = sum(p.numel() for n, p in m.named_parameters() if p.dim() >= 2 and not n.startswith("wpe"))
    L, d = 6, 256
    attn = 2 * 2 * L * T * d       # QK^T and the weighted sum of V, per token, full T x T as computed
    return {"forward": int(fwd), "backward": int(bwd), "ratio_bwd_fwd": r(bwd / fwd, 4), "tokens": tokens,
            "N": N, "N_matrix": int(n_mat), "six_N_tokens": 6 * N * tokens,
            "two_Nmat_plus_attn_per_token": 2 * n_mat + attn, "forward_per_token": r(fwd / tokens, 6),
            "total_over_6ND": r((fwd + bwd) / (6 * N * tokens), 4)}


def timing(x, y):
    m = C.build("wren", DEV, 0)
    opt = torch.optim.AdamW(PT.param_groups(m, 0.1), lr=1e-5, betas=(0.9, 0.95), eps=1e-8, fused=True)
    ev = lambda: torch.cuda.Event(enable_timing=True)
    f_ms, b_ms, o_ms = [], [], []
    for i in range(25):
        e0, e1, e2, e3 = ev(), ev(), ev(), ev()
        e0.record()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = m(x, y)[1]
        e1.record(); loss.backward(); e2.record()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True); e3.record()
        torch.cuda.synchronize()
        if i >= 5:
            f_ms.append(e0.elapsed_time(e1)); b_ms.append(e1.elapsed_time(e2)); o_ms.append(e2.elapsed_time(e3))
    med = lambda a: r(sorted(a)[len(a) // 2], 3)
    return {"forward": med(f_ms), "backward": med(b_ms), "clip_and_adamw": med(o_ms), "note": "rough, one RTX 5090, shared machine"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if not a.runs:
        res = trace()
        res["torch"] = torch.__version__
        with open(os.path.join(OUT, "trace.json"), "w") as f:
            json.dump(res, f, indent=1, ensure_ascii=False)
        print("trace written", res["loss_init"], res["grad_norm_before_clip"], flush=True)
    else:
        runs = {}
        for name, kw in [("warm300_lr3e-3", dict(peak=3e-3, warmup=300)), ("warm0_lr3e-3", dict(peak=3e-3, warmup=0)),
                         ("warm300_lr1e-2", dict(peak=1e-2, warmup=300)), ("warm0_lr1e-2", dict(peak=1e-2, warmup=0)),
                         ("warm300_lr3e-2", dict(peak=3e-2, warmup=300)), ("warm0_lr3e-2", dict(peak=3e-2, warmup=0)),
                         ("docmask_lr3e-3", dict(peak=3e-3, warmup=300, mask=True))]:
            runs[name] = run(1000, **kw)
        for s in (1, 2):
            runs[f"warm300_lr3e-3_seed{s}"] = run(1000, 3e-3, 300, seed=s)
            runs[f"docmask_lr3e-3_seed{s}"] = run(1000, 3e-3, 300, seed=s, mask=True)
            runs[f"warm0_lr3e-3_seed{s}"] = run(1000, 3e-3, 0, seed=s)   # added after the first runs showed the plateau
        with open(os.path.join(OUT, "runs.json"), "w") as f:
            json.dump(runs, f)
        print("runs written", flush=True)


if __name__ == "__main__":
    main()

