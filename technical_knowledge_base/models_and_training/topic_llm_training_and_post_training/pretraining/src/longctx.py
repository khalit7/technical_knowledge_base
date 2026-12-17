"""longctx.py: train short, read long (lesson 7, Long-context extension).

A wren with RoPE positions (the world's model with pos="rope" in place of the learned position table, base 10,000) is
pretrained on TinyStories windows of 128 tokens, then read at 512 tokens, with and without a short long-context stage:
  short      the 128-token model as it is, read at 512 (positions 129 to 512 never seen in training)
  pi         the same weights, positions divided by 4 at reading time (position interpolation, no training)
  ext-10k    a long-context stage: --ext-steps more steps on 512-token windows, RoPE base unchanged (10,000)
  ext-100k   the same stage with the RoPE base raised to 100,000 before it starts
  ref-512    for reference: a wren trained on 512-token windows from the start for the same total tokens
Measured on each:
  loss by position  next-token loss on 512-token TinyStories validation windows (all of them), averaged over positions
                    1-128, 129-256, 257-384, 385-512 and per position
  copy test         400 validation stories cut to 200 tokens, each shown twice in one window (<|endoftext|> S <|endoftext|> S):
                    the mean loss on the second copy, where every token can be read 201 positions back; and on the first
  copy_short        the control: the same with 50-token stories, 51 positions back (inside the 128 trained positions)
Writes runs/longctx.json. Run from src/: sh ../../src/world/gpu.sh l7 $P longctx.py
"""
import argparse, copy, json, math, os, sys, time

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402
from tiny_gpt import GPT, GPTConfig  # noqa: E402


def cfg(ctx, theta, scaling=None):
    return GPTConfig(vocab_size=C.VOCAB, ctx=ctx, pos="rope", rope_theta=theta, rope_scaling=scaling, **C.LADDER["wren"])


def param_groups(model, wd):
    dec = [p for p in model.parameters() if p.dim() >= 2]
    nod = [p for p in model.parameters() if p.dim() < 2]
    return [{"params": dec, "weight_decay": wd}, {"params": nod, "weight_decay": 0.0}]


def train(model, T, steps, lr_fn, seed, tokens_per_step=16384, start_window=0):
    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // T
    perm = np.random.default_rng(seed).permutation(n_win)
    B = tokens_per_step // T
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=lr_fn(0), betas=(0.9, 0.95), eps=1e-8, fused=True)
    rows, acc = [], 0.0
    model.train()
    for k in range(steps):
        for g in opt.param_groups:
            g["lr"] = lr_fn(k)
        ix = perm[start_window + k * B:start_window + (k + 1) * B]
        xy = torch.from_numpy(np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in ix])).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(xy[:, :-1], xy[:, 1:])[1]
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        acc += loss.item()
        if (k + 1) % 100 == 0:
            rows.append({"step": k + 1, "loss": round(acc / 100, 5)}); acc = 0.0
    return rows


@torch.no_grad()
def by_position(model, T=512, batch=64):
    model.eval()
    va = C.load_bin("val")
    n = (len(va) - 1) // T
    tot = torch.zeros(T, device="cuda"); cnt = 0
    for b0 in range(0, n, batch):
        ix = range(b0, min(n, b0 + batch))
        xy = torch.from_numpy(np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in ix])).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = model(xy[:, :-1])[0]
        l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="none").view(len(ix), T)
        tot += l.sum(0); cnt += len(ix)
    per = (tot / cnt).tolist()
    model.train()
    return {"per_position": [round(x, 4) for x in per],
            "buckets": {f"{a + 1}-{a + 128}": round(float(np.mean(per[a:a + 128])), 4) for a in range(0, T, 128)},
            "windows": cnt}


def copy_items(n=400, L=200, seed=3):
    va = np.asarray(C.load_bin("val"))
    z = np.flatnonzero(va == C.EOT)
    b = [(s + 1, e) for s, e in zip(z, np.append(z[1:], len(va))) if e - s - 1 >= L]
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(b), n, replace=False)
    return [va[b[i][0]:b[i][0] + L].astype(np.int64) for i in pick]


@torch.no_grad()
def copy_test(model, items, batch=50):
    model.eval()
    L = len(items[0])
    first, second = [], []
    for b0 in range(0, len(items), batch):
        rows = [np.concatenate([[C.EOT], s, [C.EOT], s]) for s in items[b0:b0 + batch]]
        xy = torch.from_numpy(np.stack(rows)).cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = model(xy[:, :-1])[0]
        l = F.cross_entropy(logits.float().reshape(-1, C.VOCAB), xy[:, 1:].reshape(-1), reduction="none").view(len(rows), -1)
        # targets: position t predicts xy[t+1]; first copy tokens 2..L (predicted from inside the copy), second copy all L
        first.append(l[:, 1:L].mean(1)); second.append(l[:, L + 1:2 * L + 1].mean(1))
    model.train()
    f, s = torch.cat(first), torch.cat(second)
    return {"first_copy": round(f.mean().item(), 4), "second_copy": round(s.mean().item(), 4), "n": len(items), "story_tokens": L,
            "distance": L + 1}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short-steps", type=int, default=4000)
    ap.add_argument("--ext-steps", type=int, default=300)
    ap.add_argument("--lr", type=float, default=3e-3)
    a = ap.parse_args()
    C.set_deterministic()
    t0 = time.time()
    items = copy_items()
    items_short = copy_items(L=50)   # the control: the same test 51 positions back, inside every model's trained window
    peak, W = a.lr, 300
    out = {"config": vars(a) | {"model": "wren with RoPE (head width 32), base 10,000", "tokens_per_step": 16384,
                                "short_ctx": 128, "long_ctx": 512}, "runs": {}}

    def measure(m, name, extra=None):
        r = {"by_position": by_position(m), "copy": copy_test(m, items), "copy_short": copy_test(m, items_short)} | (extra or {})
        out["runs"][name] = r
        print(name, r["by_position"]["buckets"], r["copy"], round(time.time() - t0), "s", flush=True)

    # the short model: warmup, constant, linear decay over the last 20% (WSD)
    def wsd(total):
        return lambda k: peak * (k + 1) / W if k < W else (peak if k < 0.8 * total else peak * (total - k) / (0.2 * total))
    torch.manual_seed(0)
    short = GPT(cfg(128, 10000.0)).cuda()
    rows = train(short, 128, a.short_steps, wsd(a.short_steps), seed=0)
    out["short_rows"] = rows
    sd = copy.deepcopy(short.state_dict())
    long_view = GPT(cfg(512, 10000.0)).cuda(); long_view.load_state_dict(sd)
    measure(long_view, "short", {"train_loss_end": rows[-1]["loss"]})
    pi = GPT(cfg(512, 10000.0, {"type": "linear", "factor": 4.0})).cuda(); pi.load_state_dict(sd)
    measure(pi, "pi")
    for theta in (10000.0, 100000.0):
        m = GPT(cfg(512, theta)).cuda(); m.load_state_dict(sd)
        ext_lr = peak * 0.1
        r = train(m, 512, a.ext_steps, lambda k: ext_lr * (k + 1) / 30 if k < 30 else ext_lr * (a.ext_steps - k) / (a.ext_steps - 30),
                  seed=1, start_window=0)
        measure(m, f"ext-{int(theta / 1000)}k", {"rows": r, "ext_peak_lr": ext_lr, "ext_tokens": a.ext_steps * 16384})
    torch.manual_seed(0)
    ref = GPT(cfg(512, 10000.0)).cuda()
    rr = train(ref, 512, a.short_steps + a.ext_steps, wsd(a.short_steps + a.ext_steps), seed=0)
    measure(ref, "ref-512", {"train_loss_end": rr[-1]["loss"]})
    out["wall_s"] = round(time.time() - t0, 1)
    C.write_json(os.path.join(HERE, "runs", "longctx.json"), out)
    print("done", out["wall_s"])


if __name__ == "__main__":
    main()
