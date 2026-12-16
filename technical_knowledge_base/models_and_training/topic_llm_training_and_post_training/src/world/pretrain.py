"""pretrain.py: pretrain any ladder size from scratch on TinyStories (next-token prediction).

  python pretrain.py --size robin --name robin-base                 # the canonical run: one epoch of all ~486M tokens
  python pretrain.py --size wren --tokens 50e6 --lr 3e-3 --name x   # any variant (lessons vary lr, schedule, batch, dtype)

The loop, in order: a packed batch of windows -> forward (bf16 autocast) -> mean next-token cross-entropy ->
backward -> clip the gradient norm to 1.0 -> AdamW step -> learning-rate schedule (linear warmup, then cosine down
to 10% of the peak). Data order: the training tokens are cut into non-overlapping windows of 257 tokens (256 inputs,
256 targets), shuffled once with the seed; step k takes windows k*B .. k*B+B-1, so one epoch sees every token once
and the data position is just the step number (what resume needs).

Writes runs/<name>.json (config and a log row every --log-every steps: step, tokens, lr, train loss averaged over
the last rows' steps, grad norm before clipping, tokens/s; held-out loss on 512 validation windows every
--eval-every steps; the full validation loss at the end), <ckpt>/<name>.pt (weights) and <ckpt>/<name>.state.pt
(weights, optimizer, step, RNG states: a full training state to resume from).
"""
import argparse, math, os, time

import numpy as np
import torch

import common as C


def lr_at(step, total, peak, warmup, schedule, final_frac=0.1):
    if step < warmup:
        return peak * (step + 1) / warmup
    if schedule == "constant":
        return peak
    p = (step - warmup) / max(1, total - warmup)
    if schedule == "cosine":
        return peak * (final_frac + (1 - final_frac) * 0.5 * (1 + math.cos(math.pi * p)))
    if schedule == "wsd":                         # warmup, stable, then a linear decay over the last 20% of steps
        return peak if p < 0.8 else peak * (final_frac + (1 - final_frac) * (1 - p) / 0.2)
    raise ValueError(schedule)


def param_groups(model, wd):
    """Weight decay on matrices (2-D: linear weights and the embedding tables), none on norms and biases."""
    dec = [p for p in model.parameters() if p.dim() >= 2]
    nod = [p for p in model.parameters() if p.dim() < 2]
    return [{"params": dec, "weight_decay": wd}, {"params": nod, "weight_decay": 0.0}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="robin", choices=list(C.LADDER))
    ap.add_argument("--name", required=True)
    ap.add_argument("--tokens", type=float, default=None, help="training tokens (default: one epoch of train.bin)")
    ap.add_argument("--batch", type=int, default=64, help="sequences per step (each 256 tokens)")
    ap.add_argument("--lr", type=float, default=None, help="peak learning rate (default by size)")
    ap.add_argument("--warmup", type=int, default=300)
    ap.add_argument("--schedule", default="cosine", choices=["cosine", "constant", "wsd"])
    ap.add_argument("--wd", type=float, default=0.1)
    ap.add_argument("--clip", type=float, default=1.0)
    ap.add_argument("--dtype", default="bf16", choices=["bf16", "fp32"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=100)
    ap.add_argument("--eval-every", type=int, default=1000)
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args()
    C.set_deterministic()
    dev = "cuda"
    default_lr = {"pip": 3e-3, "wren": 3e-3, "finch": 2e-3, "robin": 1.5e-3, "owl": 6e-4, "heron": 4e-4}
    peak = a.lr or default_lr[a.size]

    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // C.CTX
    perm = np.random.default_rng(a.seed).permutation(n_win)
    tok_per_step = a.batch * C.CTX
    total = int((a.tokens or n_win * C.CTX) // tok_per_step)
    total = min(total, n_win // a.batch)        # one epoch at most: no window is repeated

    model = C.build(a.size, dev, a.seed)
    opt = torch.optim.AdamW(param_groups(model, a.wd), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    amp = torch.autocast("cuda", dtype=torch.bfloat16, enabled=(a.dtype == "bf16"))
    pc = C.n_params(a.size)
    log = {"name": a.name, "size": a.size, "params": pc["total"], "params_non_embedding": pc["non_embedding"],
           "config": vars(a) | {"peak_lr": peak, "steps": total, "tokens_per_step": tok_per_step,
                                "tokens": total * tok_per_step, "betas": [0.9, 0.95], "final_lr_frac": 0.1,
                                "torch": torch.__version__, "gpu": torch.cuda.get_device_name()},
           "init_heldout_loss": C.heldout_loss(model, 512), "rows": [], "evals": []}
    print(a.name, a.size, pc["total"], "params", total, "steps", flush=True)
    t_last, tok_last, acc, nacc, t0 = time.time(), 0, 0.0, 0, time.time()
    for step in range(total):
        lr = lr_at(step, total, peak, a.warmup, a.schedule)
        for g in opt.param_groups:
            g["lr"] = lr
        ix = perm[step * a.batch:(step + 1) * a.batch]
        xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
        with amp:
            loss = model(xy[:, :-1], xy[:, 1:])[1]
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), a.clip)
        opt.step(); opt.zero_grad(set_to_none=True)
        acc += loss.item(); nacc += 1
        if (step + 1) % a.log_every == 0 or step == total - 1:
            torch.cuda.synchronize(); now = time.time()
            done_tok = (step + 1) * tok_per_step
            log["rows"].append({"step": step + 1, "tokens": done_tok, "lr": lr, "loss": round(acc / nacc, 5),
                                "grad_norm": round(gn.item(), 4), "tok_per_s": round((done_tok - tok_last) / (now - t_last))})
            acc, nacc, t_last, tok_last = 0.0, 0, now, done_tok
        if (step + 1) % a.eval_every == 0 and step < total - 1:
            log["evals"].append({"step": step + 1, "tokens": (step + 1) * tok_per_step,
                                 "heldout_loss": round(C.heldout_loss(model, 512), 5)})
            print(log["rows"][-1], log["evals"][-1], round(time.time() - t0), "s", flush=True)
    log["wall_s"] = round(time.time() - t0, 1)
    log["final_heldout_loss_512"] = round(C.heldout_loss(model, 512), 5)
    log["final_heldout_loss"] = round(C.heldout_loss(model), 5)
    log["evals"].append({"step": total, "tokens": total * tok_per_step, "heldout_loss": log["final_heldout_loss_512"]})
    log["peak_mem_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    if not a.no_save:
        meta = {"size": a.size, "run": a.name}
        C.save_weights(model, a.name, meta)
        torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "step": total, "meta": meta, "args": vars(a),
                    "rng_torch": torch.get_rng_state(), "rng_cuda": torch.cuda.get_rng_state(), "perm_seed": a.seed},
                   os.path.join(C.CKPT, a.name + ".state.pt"))
        log["weights_sha256"] = sha_state(model)
    C.write_json(os.path.join(C.RUNS, a.name + ".json"), log)
    print("done", a.name, "heldout", log["final_heldout_loss"], log["wall_s"], "s", flush=True)


def sha_state(model):
    import hashlib
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        h.update(k.encode()); h.update(v.detach().float().cpu().numpy().tobytes())
    return h.hexdigest()


if __name__ == "__main__":
    main()
