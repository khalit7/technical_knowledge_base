"""measure.py: lesson 13's measurements on robin-sft (GPU, under the bench lock: sh run.sh <part> ...).

  weights   round-to-nearest weight-only quantization of the 48 block linears, every bit width and granularity,
            plus the token table; held-out loss, KL to robin-sft, top-1 flips, the Words task  -> out/weights.json
  noise     the noise floor: robin-sft re-sampled with three other seed sets; and the same weights run in fp32
            instead of bf16 (a change of numerics only)                                       -> out/noise.json
  acts      robin's activations: per-channel peaks of every block linear's input; weights AND activations in 8 or 4
            bits (per tensor, static or dynamic; per token; SmoothQuant); the KV cache in 8 and 4 bits -> out/acts.json
  methods   GPTQ and AWQ against round-to-nearest at two settings where rounding hurts         -> out/methods.json
  qat       quantization-aware training (fake quantization, straight-through gradient) against PTQ and against
            the same extra training without fake quantization                                  -> out/qat.json
  guest     the guest model (Qwen2.5-0.5B-Instruct): activation outliers per layer, and the whole model with weights
            and activations in 8 bits                                                          -> out/guest.json
  bench     a real int4 weight-only kernel against bf16 on one large layer, batch 1 to 1,024   -> out/bench.json
  qatnorm   the int4 QAT run and its control retrained, scored on the stories' own tokens (lesson 8's 'as is' figure)
                                                                                               -> out/qatnorm.json
Every result is a fresh load of robin-sft (the world's checkpoint), quantized in place, then measured.
"""
import os, sys, time

import torch

import quant as Q
from quant import C


def load():
    return C.load("robin-sft")


def measure(m, ref, with_words=True):
    r = Q.heldout(m, ref)
    if with_words:
        r.update(Q.words(m))
    return r


def part_weights():
    ref = load()
    res = {"reference": "robin-sft", "rows": []}
    base = measure(load(), None)
    base.update(kl=0.0, top1_flip=0.0)
    res["bf16"] = base
    print("bf16", {k: round(v, 4) for k, v in base.items() if isinstance(v, float)}, flush=True)
    cfgs = []
    for bits in (8, 4, 3):
        for gran, g in (("tensor", 0), ("channel", 0), ("group", 256), ("group", 128), ("group", 64), ("group", 32), ("group", 16)):
            if bits == 8 and gran == "group" and g != 64:
                continue
            cfgs.append(dict(bits=bits, gran=gran, g=g))
    cfgs += [dict(bits=2, gran="group", g=64), dict(bits=2, gran="group", g=16),
             dict(bits=4, gran="group", g=64, sym=False), dict(bits=3, gran="group", g=64, sym=False),
             dict(bits=8, gran="group", g=64, embed=True), dict(bits=4, gran="group", g=64, embed=True)]
    for c in cfgs:
        t0 = time.time()
        m = Q.quantize_weights(load(), c["bits"], c["gran"], c.get("g") or 64, c.get("sym", True), c.get("embed", False))
        r = measure(m, ref)
        r.update(c, seconds=round(time.time() - t0, 1))
        res["rows"].append(r)
        print(c, {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, flush=True)
        del m
        Q.save("weights", res)


def part_noise():
    ref = load()
    res = {"seed_sets": []}
    for off in (100000, 200000, 300000):
        r = Q.words(load(), seed_offset=off)
        r["seed_offset"] = off
        res["seed_sets"].append(r)
        print("seeds +", off, {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, flush=True)
    m = load()
    res["fp32_vs_bf16"] = Q.heldout(m, ref, autocast=False)
    print("fp32", res["fp32_vs_bf16"], flush=True)
    Q.save("noise", res)


# ------------------------------------------------------------------------------------------------ activations
def calib_batch(dev="cuda"):
    """The 128 calibration chats as one right-padded batch, with a mask of the real positions."""
    seqs = [s[:-1] for s in Q.calib_examples()]
    T = max(len(s) for s in seqs)
    x = torch.full((len(seqs), T), C.EOT, dtype=torch.long)
    mask = torch.zeros((len(seqs), T), dtype=torch.bool)
    for i, s in enumerate(seqs):
        x[i, :len(s)] = torch.tensor(s); mask[i, :len(s)] = True
    return x.to(dev), mask.to(dev)


@torch.no_grad()
def collect_inputs(model, modules, x, mask):
    """Inputs of the given linear modules on the calibration batch (real positions only), as fp32 (tokens, channels)."""
    box, hs = {}, []
    for nm, m in modules:
        hs.append(m.register_forward_pre_hook(lambda mod, inp, nm=nm: box.__setitem__(nm, inp[0].float()[mask])))
    with torch.autocast("cuda", dtype=torch.bfloat16):
        model(x)
    for h in hs:
        h.remove()
    return box


class Div:
    """A forward pre-hook dividing a linear layer's input channels by s (SmoothQuant and AWQ move a factor s from the
    activations to the weights; in a deployed model 1/s is folded into the operation before, here it is a hook)."""

    def __init__(self, module, s):
        self.s = s
        self.h = module.register_forward_pre_hook(lambda mod, inp: ((inp[0].float() / self.s).to(inp[0].dtype),))


def input_groups(model):
    """Linear layers that read the same input: q, k and v read the first LayerNorm's output; up reads the second's;
    o reads the attention output; down reads GELU's output."""
    out = []
    for i, b in enumerate(model.blocks):
        out.append((f"blocks.{i}.qkv", [b.mix.q, b.mix.k, b.mix.v], "ln1"))
        out.append((f"blocks.{i}.o", [b.mix.o], "attn"))
        out.append((f"blocks.{i}.up", [b.ffn.up], "ln2"))
        out.append((f"blocks.{i}.down", [b.ffn.down], "gelu"))
    return out


def w8a8(m, x, mask, abits=8, mode="tensor-static", alpha=None, wbits=8):
    """Weights int `wbits` per output channel; every block linear's input int `abits` (mode); SmoothQuant at alpha on the
    LayerNorm-fed groups (q, k, v together; up), as in the paper (o and down are not smoothed)."""
    hooks = []
    groups = input_groups(m)
    X = collect_inputs(m, [(nm, mods[0]) for nm, mods, _ in groups], x, mask)
    with torch.no_grad():
        for nm, mods, kind in groups:
            xs = X[nm]
            s = None
            if alpha is not None and kind in ("ln1", "ln2"):
                amax_x = xs.abs().amax(0).clamp(min=1e-5)
                amax_w = torch.cat([mm.weight for mm in mods], 0).abs().amax(0).clamp(min=1e-5)
                s = (amax_x ** alpha / amax_w ** (1 - alpha)).clamp(min=1e-5)
                for mm in mods:
                    mm.weight.mul_(s)
                xs = xs / s
            amax = float(xs.abs().max())
            for mm in mods:
                mm.weight.copy_(Q.quantize(mm.weight, wbits, "channel"))
                hooks.append(Q.ActQuant(mm, abits, mode, amax=amax, smooth=s))
    return hooks


def part_acts():
    ref = load()
    x, mask = calib_batch()
    res = {"calib_tokens": int(mask.sum()), "survey": [], "rows": []}
    m = load()
    groups = input_groups(m)
    X = collect_inputs(m, [(nm, mods[0]) for nm, mods, _ in groups], x, mask)
    for nm, mods, kind in groups:
        cm = X[nm].abs().amax(0)
        top = torch.argsort(cm, descending=True)[:8]
        res["survey"].append({"name": nm, "input": kind, "channels": int(cm.numel()), "peak": float(cm.max()),
                              "median_peak": float(cm.median()), "ratio": float(cm.max() / cm.median()),
                              "top": [[int(c), float(cm[c])] for c in top],
                              "frac_tokens_top_channel_is_max": float((X[nm].abs().argmax(1) == top[0]).float().mean()),
                              "sorted_peaks": [round(float(v), 4) for v in torch.sort(cm, descending=True).values.tolist()]})
    print("survey", [(r["name"], round(r["ratio"], 1)) for r in res["survey"]], flush=True)
    del m
    cfgs = [dict(label="W8 per channel, activations 16-bit", wbits=8, abits=None),
            dict(label="W8A8 per tensor, static", wbits=8, abits=8, mode="tensor-static"),
            dict(label="W8A8 per tensor, dynamic", wbits=8, abits=8, mode="tensor-dynamic"),
            dict(label="W8A8 per token", wbits=8, abits=8, mode="token"),
            dict(label="W8A8 per tensor, static, SmoothQuant 0.5", wbits=8, abits=8, mode="tensor-static", alpha=0.5),
            dict(label="W8A4 per token", wbits=8, abits=4, mode="token"),
            dict(label="W8A4 per token, SmoothQuant 0.5", wbits=8, abits=4, mode="token", alpha=0.5),
            dict(label="W8A4 per tensor, static", wbits=8, abits=4, mode="tensor-static")]
    for c in cfgs:
        m = load()
        if c["abits"] is None:
            Q.quantize_weights(m, 8, "channel")
        else:
            w8a8(m, x, mask, c["abits"], c["mode"], c.get("alpha"), c["wbits"])
        r = measure(m, ref)
        r.update(c)
        res["rows"].append(r)
        print(c["label"], {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, flush=True)
        Q.save("acts", res)
    # SmoothQuant's alpha, held-out loss only (W8A8 per tensor, static)
    res["smooth_alpha"] = []
    for a in (0.0, 0.25, 0.5, 0.75, 0.9):
        m = load(); w8a8(m, x, mask, 8, "tensor-static", a)
        r = Q.heldout(m, ref); r["alpha"] = a
        res["smooth_alpha"].append(r)
        print("alpha", a, r, flush=True)
    # the KV cache: keys and values (the k and v layers' outputs, what the cache stores) quantized per token and head
    res["kv"] = []
    for bits in (8, 4):
        m = load(); hs = []
        for b in m.blocks:
            for mm in (b.mix.k, b.mix.v):
                hs.append(mm.register_forward_hook(lambda mod, inp, out, bits=bits: Q.quantize(
                    out.float().reshape(-1, 64), bits, "channel").reshape(out.shape).to(out.dtype)))
        r = measure(m, ref); r["bits"] = bits
        res["kv"].append(r)
        print("kv", bits, {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, flush=True)
    Q.save("acts", res)


# ------------------------------------------------------------------------------------------------ GPTQ and AWQ
@torch.no_grad()
def gptq_layer(W, H, bits, gran, g=64, damp=0.01):
    """GPTQ (Frantar et al. 2022, Algorithm 1, without lazy batching): quantize W's columns in order; after each,
    spread its rounding error over the columns not yet quantized, weighted by the inverse Hessian of the layer's
    output error (H = 2 X^T X / n from the calibration inputs X). Symmetric codes as quantize(); a group's scale is
    set from the (already updated) weights when the group is reached; per channel, from the original row."""
    W = W.clone().float()
    n_in = W.shape[1]
    H = H.clone()
    dead = torch.diag(H) == 0
    H[dead, dead] = 1; W[:, dead] = 0
    H += damp * torch.mean(torch.diag(H)) * torch.eye(n_in, device=W.device)
    U = torch.linalg.cholesky(torch.cholesky_inverse(torch.linalg.cholesky(H)), upper=True)
    qmax = 2 ** (bits - 1) - 1
    Qw = torch.zeros_like(W)
    s = Q.bf16(W.abs().amax(1) / qmax) if gran == "channel" else None
    for i in range(n_in):
        if gran == "group" and i % g == 0:
            s = Q.bf16(W[:, i:i + g].abs().amax(1) / qmax)
        s2 = torch.where(s == 0, torch.ones_like(s), s)
        w = W[:, i]
        q = torch.clamp(torch.round(w / s2), -qmax, qmax) * s2
        Qw[:, i] = q
        err = (w - q) / U[i, i]
        W[:, i + 1:] -= err[:, None] * U[i, i + 1:][None, :]
    return Qw


def apply_gptq(m, x, mask, bits, gran, g=64):
    """Layer by layer in the model's order; each layer's calibration inputs come from the model with every earlier
    layer already quantized (the usual sequential GPTQ)."""
    for nm, mod in Q.block_linears(m):
        X = collect_inputs(m, [(nm, mod)], x, mask)[nm]
        H = 2 * X.T @ X / X.shape[0]
        with torch.no_grad():
            mod.weight.copy_(gptq_layer(mod.weight, H, bits, gran, g))


def apply_awq(m, x, mask, bits, gran, g=64, grid=20):
    """AWQ (Lin et al. 2023): per input group, s = mean|x|^a per channel (normalised), a searched on a grid in [0, 1]
    for the lowest output error on the calibration inputs; weights become Q(W s), the input is divided by s.
    q, k and v share one s (they read the same input)."""
    hooks, alphas = [], {}
    for nm, mods, kind in input_groups(m):
        X = collect_inputs(m, [(nm, mods[0])], x, mask)[nm]
        Wcat = torch.cat([mm.weight.float() for mm in mods], 0)
        Y = X @ Wcat.T
        sx = X.abs().mean(0).clamp(min=1e-6)
        best = None
        for k in range(grid + 1):
            a = k / grid
            s = sx ** a
            s = s / torch.sqrt(s.max() * s.min())
            Wq = Q.quantize(Wcat * s, bits, gran, g)
            e = float(torch.linalg.norm((X / s) @ Wq.T - Y) / torch.linalg.norm(Y))
            if best is None or e < best[0]:
                best = (e, a, s)
        _, a, s = best
        alphas[nm] = a
        with torch.no_grad():
            for mm in mods:
                mm.weight.copy_(Q.quantize(mm.weight.float() * s, bits, gran, g))
                hooks.append(Div(mm, s))
    return hooks, alphas


def layer_error(m0, m1, x, mask):
    """Mean relative output error of the 48 layers on the calibration inputs of the unquantized model."""
    errs = []
    X = collect_inputs(m0, Q.block_linears(m0), x, mask)
    for (nm, a), (_, b) in zip(Q.block_linears(m0), Q.block_linears(m1)):
        Y0 = X[nm] @ a.weight.float().T
        errs.append(float(torch.linalg.norm(X[nm] @ b.weight.float().T - Y0) / torch.linalg.norm(Y0)))
    return sum(errs) / len(errs)


def part_methods():
    ref = load()
    x, mask = calib_batch()
    res = {"settings": [], "calib_tokens": int(mask.sum())}
    for bits, gran, g in ((4, "channel", 64), (3, "group", 64), (3, "channel", 64)):
        row = {"bits": bits, "gran": gran, "g": g}
        for meth in ("rtn", "gptq", "awq"):
            t0 = time.time()
            m = load()
            if meth == "rtn":
                Q.quantize_weights(m, bits, gran, g)
            elif meth == "gptq":
                apply_gptq(m, x, mask, bits, gran, g)
            else:
                _, al = apply_awq(m, x, mask, bits, gran, g)
                row["awq_alphas"] = al
            r = measure(m, ref)
            r["seconds"] = round(time.time() - t0, 1)
            if meth != "awq":   # weight error (AWQ's weights are rescaled, so compare outputs only)
                r["weight_error"] = float(sum(torch.linalg.norm(b.weight.float() - a.weight.float()) / torch.linalg.norm(a.weight.float())
                                             for (_, a), (_, b) in zip(Q.block_linears(ref), Q.block_linears(m))) / 48)
                r["layer_output_error"] = layer_error(ref, m, x, mask)
            row[meth] = r
            print(bits, gran, meth, {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, flush=True)
        res["settings"].append(row)
        Q.save("methods", res)


# ------------------------------------------------------------------------------------------------ QAT
def part_qat():
    """Continue robin-sft's training for one epoch of the same SFT data (lr 1e-4, warmup 20, cosine to 10%), with the
    block linears' weights fake-quantized in the forward pass (straight-through gradient), then deploy with plain
    round-to-nearest at the same setting. The control run is the same epoch without fake quantization."""
    import random
    import torch.nn.functional as F
    from sft import load_pool, pad_batch, masked_loss
    from pretrain import lr_at, param_groups
    ref = load()
    res = {"recipe": "1 epoch of the training pool (414 steps of 32), AdamW (0.9, 0.95), lr 1e-4, warmup 20, cosine to 10%, wd 0.1, clip 1.0, seed 0", "runs": []}
    data = [C.chat_example(e["words"], e["story"]) for e in load_pool()]
    for bits, gran, g in ((4, "channel", 64), (3, "group", 64)):
        for qat in (True, False):
            torch.manual_seed(0)
            m = load().train()
            lin = [mod for _, mod in Q.block_linears(m)]
            if qat:
                for mod in lin:
                    mod.forward = (lambda x, mod=mod: F.linear(x, mod.weight + (Q.quantize(mod.weight, bits, gran, g) - mod.weight).detach()))
            opt = torch.optim.AdamW(param_groups(m, 0.1), lr=1e-4, betas=(0.9, 0.95), fused=True)
            rng = random.Random(0)
            order = list(range(len(data))); rng.shuffle(order)
            steps = len(data) // 32
            curve, acc = [], 0.0
            t0 = time.time()
            for st in range(steps):
                for gr in opt.param_groups:
                    gr["lr"] = lr_at(st, steps, 1e-4, 20, "cosine")
                bb = [data[i] for i in order[st * 32:(st + 1) * 32]]
                xb, yb, mb = pad_batch([s for s, _ in bb], [k for _, k in bb], "cuda")
                loss = masked_loss(m, xb, yb, mb)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
                opt.step(); opt.zero_grad(set_to_none=True)
                acc += loss.item()
                if (st + 1) % 23 == 0:
                    curve.append([st + 1, round(acc / 23, 5)]); acc = 0.0
            for mod in lin:
                if "forward" in mod.__dict__:
                    del mod.forward
            m.eval()
            r = {"bits": bits, "gran": gran, "g": g, "qat": qat, "train_seconds": round(time.time() - t0, 1), "curve": curve}
            r["before_rounding"] = Q.heldout(m, ref)
            Q.quantize_weights(m, bits, gran, g)
            r.update(measure(m, ref))
            res["runs"].append(r)
            print(bits, gran, "qat" if qat else "control", {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, r["before_rounding"], flush=True)
            Q.save("qat", res)


def part_qatnorm():
    """Review round 4: how much of the extra epoch's plain-story rise is format. The int4 per-channel QAT run and its
    control are retrained exactly as in part_qat (seed 0) and scored, with robin-sft and robin-sft rounded, with lesson 8's
    supervised_fine_tuning/src/plain_normalised.py scoring, beside the world's held-out loss. The page quotes only the
    "as is" other_tokens_loss (each validation story alone, unchanged, no end-of-text target, newline tokens excluded);
    the "normalised" field is also written but biased (lesson 8's review) and never quoted."""
    import random
    import torch.nn.functional as F
    import pyarrow.parquet as pq
    from sft import load_pool, pad_batch, masked_loss
    from pretrain import lr_at, param_groups
    sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../supervised_fine_tuning/src")))
    import plain_normalised as PN
    tok = C.tokenizer()
    val = [t.strip() for t in pq.read_table(os.path.join(C.DL, PN.VAL)).column("text").to_pylist() if t and t.strip()]
    nl = torch.tensor(sorted(i for i in range(C.BASE_VOCAB) if "\n" in tok.decode([i]))).cuda()
    sets = {k: [([C.EOT] + e.ids)[:C.CTX + 1] for e in tok.encode_batch([f(t) for t in val])]
            for k, f in (("as is", lambda t: t), ("normalised", lambda t: t.replace("\n\n", "\n")))}
    ref = load()
    res = {"note": part_qatnorm.__doc__, "models": {}}

    def score(name, m):
        m.eval()
        res["models"][name] = {"heldout_loss": Q.heldout(m, ref)["heldout_loss"], **{k: PN.score(m, v, nl) for k, v in sets.items()}}
        print(name, res["models"][name], flush=True)
        Q.save("qatnorm", res)

    score("robin-sft", load())
    m = load(); Q.quantize_weights(m, 4, "channel", 64); score("robin-sft int4 channel", m)
    data = [C.chat_example(e["words"], e["story"]) for e in load_pool()]
    for qat in (True, False):
        torch.manual_seed(0)
        m = load().train()
        lin = [mod for _, mod in Q.block_linears(m)]
        if qat:
            for mod in lin:
                mod.forward = (lambda x, mod=mod: F.linear(x, mod.weight + (Q.quantize(mod.weight, 4, "channel", 64) - mod.weight).detach()))
        opt = torch.optim.AdamW(param_groups(m, 0.1), lr=1e-4, betas=(0.9, 0.95), fused=True)
        rng = random.Random(0)
        order = list(range(len(data))); rng.shuffle(order)
        steps = len(data) // 32
        for st in range(steps):
            for gr in opt.param_groups:
                gr["lr"] = lr_at(st, steps, 1e-4, 20, "cosine")
            bb = [data[i] for i in order[st * 32:(st + 1) * 32]]
            xb, yb, mb = pad_batch([s_ for s_, _ in bb], [k for _, k in bb], "cuda")
            loss = masked_loss(m, xb, yb, mb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            opt.step(); opt.zero_grad(set_to_none=True)
        for mod in lin:
            if "forward" in mod.__dict__:
                del mod.forward
        nm = "QAT int4 channel" if qat else "control"
        score(nm + ", before rounding", m)
        Q.quantize_weights(m, 4, "channel", 64)
        score(nm + ", rounded", m)


# ------------------------------------------------------------------------------------------------ the guest model
def part_guest():
    """Qwen2.5-0.5B-Instruct (the course's guest), bf16 on the GPU. Text: TinyStories stories (calibration from the
    first training shard, evaluation from validation), each story's first token left out of the statistics (the first
    position carries 'massive activations', Sun et al. 2024)."""
    import pyarrow.parquet as pq
    from transformers import AutoModelForCausalLM, AutoTokenizer
    REPO, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV)
    dl = C.DL

    def texts(fn, n):
        t = pq.read_table(os.path.join(dl, fn), columns=["text"]).column("text").to_pylist()
        return [s.strip() for s in t[:n]]
    import glob
    cal = texts(os.path.basename(sorted(glob.glob(os.path.join(dl, "train-00000-*.parquet")))[0]), 64)
    ev = texts(os.path.basename(sorted(glob.glob(os.path.join(dl, "validation-*.parquet")))[0]), 256)

    def batch(ts, T=256):
        enc = [tok(s).input_ids[:T] for s in ts]
        L = max(len(e) for e in enc)
        x = torch.full((len(enc), L), tok.pad_token_id or 0, dtype=torch.long)
        mk = torch.zeros((len(enc), L), dtype=torch.bool)
        for i, e in enumerate(enc):
            x[i, :len(e)] = torch.tensor(e); mk[i, :len(e)] = True
        return x.cuda(), mk.cuda()
    xc, mc = batch(cal)
    xe, me = batch(ev)

    def loadg():
        return AutoModelForCausalLM.from_pretrained(REPO, revision=REV, dtype=torch.bfloat16).cuda().eval()

    def groups_g(mm):
        out = []
        for i, L in enumerate(mm.model.layers):
            a, f = L.self_attn, L.mlp
            out += [(f"layers.{i}.qkv", [a.q_proj, a.k_proj, a.v_proj], "norm"), (f"layers.{i}.o", [a.o_proj], "attn"),
                    (f"layers.{i}.gate_up", [f.gate_proj, f.up_proj], "norm"), (f"layers.{i}.down", [f.down_proj], "act")]
        return out

    @torch.no_grad()
    def inputs(mm, mods, x, mk):
        box, hs, cur = {}, [], {}
        mk2 = mk.clone(); mk2[:, 0] = False
        for nm, mod in mods:
            hs.append(mod.register_forward_pre_hook(lambda mod_, inp, nm=nm: box.setdefault(nm, []).append(inp[0].float()[cur["m"]])))
        for b0 in range(0, len(x), 16):
            cur["m"] = mk2[b0:b0 + 16]
            mm.model(input_ids=x[b0:b0 + 16], attention_mask=mk[b0:b0 + 16].long())
        for h in hs:
            h.remove()
        return {k: torch.cat(v) for k, v in box.items()}

    @torch.no_grad()
    def ppl(mm, ref=None):
        """Loss on the evaluation stories, and against the reference model (a second, unquantized copy) KL and flips,
        16 stories at a time (the full logits of all 256 would not fit)."""
        nll = kl = fl = cnt = 0.0
        for b0 in range(0, len(xe), 16):
            x, mk = xe[b0:b0 + 16], me[b0:b0 + 16]
            lp = mm(input_ids=x, attention_mask=mk.long()).logits.float()[:, :-1].log_softmax(-1)
            valid = mk[:, 1:] & mk[:, :-1]
            nll += float(-lp.gather(-1, x[:, 1:, None])[..., 0][valid].sum())
            if ref is not None:
                lr_ = ref(input_ids=x, attention_mask=mk.long()).logits.float()[:, :-1].log_softmax(-1)
                kl += float((lr_.exp() * (lr_ - lp)).sum(-1)[valid].sum())
                fl += float((lr_.argmax(-1) != lp.argmax(-1))[valid].sum())
            cnt += float(valid.sum())
        r = {"loss": nll / cnt, "tokens": int(cnt)}
        if ref is not None:
            r.update(kl=kl / cnt, top1_flip=fl / cnt)
        return r, None

    res = {"model": REPO, "revision": REV, "calib_stories": len(cal), "eval_stories": len(ev), "survey": [], "rows": []}
    m = loadg()
    G = groups_g(m)
    X = inputs(m, [(nm, mods[0]) for nm, mods, _ in G], xc, mc)
    for nm, mods, kind in G:
        cm = X[nm].abs().amax(0)
        top = torch.argsort(cm, descending=True)[:8]
        res["survey"].append({"name": nm, "input": kind, "channels": int(cm.numel()), "peak": float(cm.max()),
                              "median_peak": float(cm.median()), "ratio": float(cm.max() / cm.median()),
                              "top": [[int(c), float(cm[c])] for c in top],
                              "frac_tokens_top_channel_is_max": float((X[nm].abs().argmax(1) == top[0]).float().mean()),
                              "sorted_peaks": [round(float(v), 3) for v in torch.sort(cm, descending=True).values[:64].tolist()]})
    print("guest survey", [(r["name"], round(r["ratio"], 1)) for r in res["survey"]], flush=True)
    if os.environ.get("GUEST0"):
        del X
        torch.cuda.empty_cache()
        return guest_first_position(m, G, xc, mc, ppl, loadg, groups_g, inputs, res)
    base, _ = ppl(m)
    res["bf16"] = base
    print("guest bf16", base, flush=True)
    refm = m

    def qg(mm, wbits, abits, mode, alpha=None, wgran="channel"):
        hooks = []
        Gm = groups_g(mm)
        Xm = inputs(mm, [(nm, mods[0]) for nm, mods, _ in Gm], xc, mc)
        with torch.no_grad():
            for nm, mods, kind in Gm:
                xs = Xm[nm]; s = None
                if alpha is not None and kind == "norm":
                    ax = xs.abs().amax(0).clamp(min=1e-5)
                    aw = torch.cat([q.weight.float() for q in mods], 0).abs().amax(0).clamp(min=1e-5)
                    s = (ax ** alpha / aw ** (1 - alpha)).clamp(min=1e-5)
                    for q in mods:
                        q.weight.copy_((q.weight.float() * s).to(q.weight.dtype))
                    xs = xs / s
                amax = float(xs.abs().max())
                for q in mods:
                    q.weight.copy_(Q.quantize(q.weight.float(), wbits, wgran).to(q.weight.dtype))
                    if abits:
                        hooks.append(Q.ActQuant(q, abits, mode, amax=amax, smooth=s))
        return hooks
    cfgs = [dict(label="W8 per channel, activations 16-bit", wbits=8, abits=None, mode=None),
            dict(label="W8A8 per tensor, static", wbits=8, abits=8, mode="tensor-static"),
            dict(label="W8A8 per tensor, dynamic", wbits=8, abits=8, mode="tensor-dynamic"),
            dict(label="W8A8 per token", wbits=8, abits=8, mode="token"),
            dict(label="W8A8 per tensor, static, SmoothQuant 0.5", wbits=8, abits=8, mode="tensor-static", alpha=0.5),
            dict(label="W8A8 per token, SmoothQuant 0.5", wbits=8, abits=8, mode="token", alpha=0.5),
            dict(label="W4 per group of 64, activations 16-bit", wbits=4, abits=None, mode=None, wgran="group")]
    for c in cfgs:
        m = loadg()
        qg(m, c["wbits"], c["abits"], c["mode"], c.get("alpha"), c.get("wgran", "channel"))
        r, _ = ppl(m, refm)
        r.update(c)
        res["rows"].append(r)
        print("guest", c["label"], r, flush=True)
        del m
        Q.save("guest", res)


class ActQuantSkip0(Q.ActQuant):
    """Q.ActQuant, but the first position of every sequence is left in 16 bits and kept out of the scale
    (the way LLM.int8() keeps its outliers out of the 8-bit path)."""

    def __call__(self, mod, inp):
        x = inp[0]
        rest = super().__call__(mod, (x[:, 1:],))[0]
        return (torch.cat([x[:, :1], rest], 1),)


def guest_first_position(m, G, xc, mc, ppl, loadg, groups_g, inputs, res):
    """GUEST0=1 python measure.py guest: where the guest's largest activations are (the first position against the
    rest) and W8A8 per tensor with the first position kept in 16 bits. Writes out/guest0.json."""
    out = {"model": res["model"], "revision": res["revision"], "pos0": [], "rows": []}
    box, hs, cur = {}, [], {}

    def hook(mod_, inp, nm):
        a = inp[0].float().abs()
        mk = cur["m"]
        rest = a[:, 1:][mk[:, 1:]]
        d = box.setdefault(nm, {"first_max": 0.0, "rest_max": 0.0, "rest_med": []})
        d["first_max"] = max(d["first_max"], float(a[:, 0].amax()))
        d["rest_max"] = max(d["rest_max"], float(rest.amax()))
        d["rest_med"].append(float(rest.median()))
    for nm, mods, kind in G:
        hs.append(mods[0].register_forward_pre_hook(lambda mod_, inp, nm=nm: hook(mod_, inp, nm)))
    with torch.no_grad():
        for b0 in range(0, len(xc), 16):
            cur["m"] = mc[b0:b0 + 16]
            m.model(input_ids=xc[b0:b0 + 16], attention_mask=mc[b0:b0 + 16].long())
    for h in hs:
        h.remove()
    for nm, mods, kind in G:
        d = box[nm]
        out["pos0"].append({"name": nm, "input": kind, "first_max": d["first_max"], "rest_max": d["rest_max"],
                            "rest_median_abs": sum(d["rest_med"]) / len(d["rest_med"])})
    print("pos0", [(r["name"], round(r["first_max"]), round(r["rest_max"])) for r in out["pos0"]], flush=True)
    refm = m
    for mode in ("tensor-static", "tensor-dynamic"):
        mm = loadg()
        Gm = groups_g(mm)
        Xm = inputs(mm, [(nm, mods[0]) for nm, mods, _ in Gm], xc, mc)   # first position already excluded
        with torch.no_grad():
            for nm, mods, kind in Gm:
                amax = float(Xm[nm].abs().max())
                for q in mods:
                    q.weight.copy_(Q.quantize(q.weight.float(), 8, "channel").to(q.weight.dtype))
                    ActQuantSkip0(q, 8, mode, amax=amax)
        del Xm
        torch.cuda.empty_cache()
        r, _ = ppl(mm, refm)
        r.update(label="W8A8 per tensor, " + mode.split("-")[1] + ", first position kept in 16 bits", mode=mode)
        out["rows"].append(r)
        print("guest0", r, flush=True)
        del mm
        torch.cuda.empty_cache()
    Q.save("guest0", out)


# ------------------------------------------------------------------------------------------------ a real kernel
def part_bench():
    """Times one large linear layer (4,096 inputs, 14,336 outputs: the shape of Llama 3 8B's MLP up-projection) in bf16
    against PyTorch's int4 weight-only kernel (aten._weight_int4pack_mm, groups of 128, bf16 activations), for batches of
    1 to 1,024 tokens. Random weights: speed does not depend on the values. Median of 200 timed calls after 20 warm-up
    calls, CUDA events; weights cycled through copies so they are read from memory, not the L2 cache. Also robin's own largest layer (512 x 2,048)."""
    import statistics
    res = {"gpu": torch.cuda.get_device_name(0), "torch": torch.__version__, "shapes": []}

    def timeit(f, n=200):
        for _ in range(20):
            f()
        torch.cuda.synchronize()
        ts = []
        for _ in range(n):
            a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
            a.record(); f(); b.record(); torch.cuda.synchronize()
            ts.append(a.elapsed_time(b))
        return statistics.median(ts) * 1e3   # microseconds

    for K, N in ((4096, 14336), (512, 2048)):
        torch.manual_seed(0)
        W = (torch.randn(N, K, device="cuda") * 0.02).to(torch.bfloat16)
        gs = 128
        Wq, codes, s, z = Q.quantize(W.float(), 4, "group", gs, sym=False, return_codes=True)
        codes = codes.to(torch.int32)                       # 0..15
        packed_u8 = (codes[:, ::2] << 4 | codes[:, 1::2]).to(torch.uint8)
        wpk = torch.ops.aten._convert_weight_to_int4pack(packed_u8.contiguous(), 8)
        scale = s.reshape(N, K // gs)
        # tinygemm's zero is expressed in value space: value = (code - 8) * scale + zero
        zero = ((8 - z.reshape(N, K // gs)) * scale)
        sz = torch.stack([scale, zero], -1).transpose(0, 1).contiguous().to(torch.bfloat16)
        row = {"K": K, "N": N, "bf16_bytes": N * K * 2, "int4_bytes": N * K // 2 + sz.numel() * 2, "points": []}
        xt = torch.randn(4, K, device="cuda", dtype=torch.bfloat16)
        ref = (xt.float() @ Wq.T)
        got = torch.ops.aten._weight_int4pack_mm(xt, wpk, gs, sz).float()
        row["kernel_check_max_rel_err"] = float((got - ref).abs().max() / ref.abs().max())
        # each timed call uses the next of several copies of the weights (at least 512 MB in all), so the weights come from
        # memory and not from the GPU's L2 cache (tens of MB), as they would in a real model's sequence of layers
        nb = max(1, -(-512 * 2**20 // (N * K * 2))); n4 = max(1, -(-512 * 2**20 // (N * K // 2)))
        Wc = [W.clone() for _ in range(nb)]; Pc = [wpk.clone() for _ in range(n4)]; Sc = [sz.clone() for _ in range(n4)]
        row["copies"] = {"bf16": nb, "int4": n4}
        for M in (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
            x = torch.randn(M, K, device="cuda", dtype=torch.bfloat16)
            cb, c4 = [0], [0]
            def fb():
                cb[0] = (cb[0] + 1) % nb; return x @ Wc[cb[0]].T
            def f4():
                c4[0] = (c4[0] + 1) % n4; return torch.ops.aten._weight_int4pack_mm(x, Pc[c4[0]], gs, Sc[c4[0]])
            tb = timeit(fb)
            t4 = timeit(f4)
            row["points"].append({"batch": M, "bf16_us": tb, "int4_us": t4, "bf16_GBps": N * K * 2 / tb / 1e3,
                                  "int4_GBps": row["int4_bytes"] / t4 / 1e3})
            print(K, N, M, round(tb, 1), round(t4, 1), flush=True)
        res["shapes"].append(row)
    Q.save("bench", res)


if __name__ == "__main__":
    C.set_deterministic()
    for p in sys.argv[1:]:
        print("== part", p, time.strftime("%H:%M:%S"), flush=True)
        globals()["part_" + p]()
