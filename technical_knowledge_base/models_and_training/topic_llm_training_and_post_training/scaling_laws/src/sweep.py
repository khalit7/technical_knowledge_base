"""sweep.py: the IsoFLOP sweep of lesson 4 (Scaling laws and compute-optimal training).

  sh ../../src/world/gpu.sh l4 <world venv python> sweep.py --budget 1e15 --sizes pip,wren,finch,robin

For each size at a compute budget C (FLOPs), train from scratch for D = C / (6 N) tokens, N = all parameters
(tied embeddings counted once, the world's convention), exactly as the world's pretrain.py does (its lr_at and
param_groups are imported; AdamW 0.9/0.95, weight decay 0.1 on matrices, clipping 1.0, bf16 autocast, seed 0,
batches of 64 x 256 = 16,384 tokens, the world's peak learning rate for each size), with two changes a sweep needs:
  * the cosine schedule is planned for this run's own length (warmup min(300, steps // 10), then cosine to 10%);
  * a run longer than one epoch continues on a second shuffle of the windows (seed 1), and says so in its log.
Writes out/sweep/<size>_<budget>.json (config, train loss every 50 steps, the full held-out loss at the end) and
the weights to <LLMT_DATA>/ckpt/l4/<size>_<budget>.pt (outside the repo).
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import numpy as np
import torch
import common as C
from pretrain import lr_at, param_groups

DEFAULT_LR = {"pip": 3e-3, "wren": 3e-3, "finch": 2e-3, "robin": 1.5e-3, "owl": 6e-4, "heron": 4e-4}  # = pretrain.py


def run(size, budget, tokens=None, tag=None, log_every=50):
    C.set_deterministic()
    dev = "cuda"
    N = C.n_params(size)["total"]
    tok_per_step = 64 * C.CTX
    D_target = tokens if tokens else budget / (6 * N)
    steps = max(1, int(round(D_target / tok_per_step)))
    warm = min(300, steps // 10)
    peak = DEFAULT_LR[size]
    tr = C.load_bin("train")
    n_win = (len(tr) - 1) // C.CTX
    perms = [np.random.default_rng(0).permutation(n_win)]
    per_epoch = n_win // 64
    while len(perms) * per_epoch < steps:
        perms.append(np.random.default_rng(len(perms)).permutation(n_win))
    model = C.build(size, dev, 0)
    opt = torch.optim.AdamW(param_groups(model, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    amp = torch.autocast("cuda", dtype=torch.bfloat16)
    name = tag or f"{size}_{budget:.0e}".replace("+", "")
    log = {"name": name, "size": size, "params": N, "params_non_embedding": C.n_params(size)["non_embedding"],
           "budget_target": budget, "steps": steps, "tokens": steps * tok_per_step,
           "flops_6ND": 6 * N * steps * tok_per_step, "peak_lr": peak, "warmup": warm, "schedule": "cosine to 10%",
           "epochs": steps * tok_per_step / (per_epoch * tok_per_step), "torch": torch.__version__,
           "gpu": torch.cuda.get_device_name(), "rows": []}
    print(name, N, "params", steps, "steps", round(log["epochs"], 3), "epochs", flush=True)
    t0, acc, nacc = time.time(), 0.0, 0
    for step in range(steps):
        lr = lr_at(step, steps, peak, warm, "cosine")
        for g in opt.param_groups:
            g["lr"] = lr
        ep, k = divmod(step, per_epoch)
        ix = perms[ep][k * 64:(k + 1) * 64]
        xy = torch.from_numpy(np.stack([tr[i * C.CTX:i * C.CTX + C.CTX + 1].astype(np.int64) for i in ix])).to(dev, non_blocking=True)
        with amp:
            loss = model(xy[:, :-1], xy[:, 1:])[1]
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
        acc += loss.item(); nacc += 1
        if (step + 1) % log_every == 0 or step == steps - 1:
            log["rows"].append([step + 1, round(acc / nacc, 5)]); acc, nacc = 0.0, 0
    torch.cuda.synchronize()
    log["train_s"] = round(time.time() - t0, 1)
    log["heldout_loss"] = round(C.heldout_loss(model), 5)
    log["peak_mem_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    torch.save({"model": model.state_dict(), "meta": {"size": size, "run": name}},
               os.path.join(C.CKPT, "l4", name + ".pt"))
    os.makedirs(os.path.join(HERE, "out/sweep"), exist_ok=True)
    json.dump(log, open(os.path.join(HERE, "out/sweep", name + ".json"), "w"), indent=0)
    print("done", name, "heldout", log["heldout_loss"], log["train_s"], "s", flush=True)
    del model, opt; torch.cuda.empty_cache()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--sizes", required=True)
    ap.add_argument("--tokens", type=float, default=None)
    ap.add_argument("--skip-done", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(C.CKPT, "l4"), exist_ok=True)
    for s in a.sizes.split(","):
        name = f"{s}_{a.budget:.0e}".replace("+", "")
        if a.skip_done and os.path.exists(os.path.join(HERE, "out/sweep", name + ".json")):
            continue
        run(s, a.budget, a.tokens)
