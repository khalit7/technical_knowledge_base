"""spike.py: what clipping protects under AdamW (lesson 1, section 5; review round 1, item 7). Writes out/spike.json.

Run from this folder (GPU, under the bench lock): sh ../../src/world/gpu.sh l1 <world venv python> spike.py
1. Whole runs: wren, 1,000 steps, warmup 300, seed 0, peaks 3e-3 and 1e-2, with clipping at 1.0 and without.
2. One oversized gradient: the 3e-3 run is stopped after step 500; at step 501 its gradient is multiplied by 30
   (an injected spike, standing for one bad batch), then the step is taken with clipping and without; both copies
   continue 40 normal (clipped) steps on the same batches. Per step: the loss, and the median over all matrix weights
   of |move| / learning rate, against the same 41 steps with no spike.
"""
import copy, json, math, os, time
import numpy as np
import torch
import trace_step as TS
from trace_step import C, PT, DEV, r, batch_for, heldout

SPIKE_AT, FACTOR, AFTER = 500, 30.0, 40


def make(seed=0, peak=3e-3):
    model = C.build("wren", DEV, seed)
    opt = torch.optim.AdamW(PT.param_groups(model, 0.1), lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    return model, opt


def step(model, opt, xy, lr, clip=1.0, factor=1.0):
    for g in opt.param_groups:
        g["lr"] = lr
    with torch.autocast("cuda", dtype=torch.bfloat16):
        loss = model(xy[:, :-1], xy[:, 1:])[1]
    loss.backward()
    if factor != 1.0:
        for p in model.parameters():
            p.grad.mul_(factor)
    gn = torch.nn.utils.clip_grad_norm_(model.parameters(), clip if clip else float("inf"))
    mats = [p for p in model.parameters() if p.dim() >= 2]
    before = [p.detach().clone() for p in mats]
    opt.step(); opt.zero_grad(set_to_none=True)
    mv = torch.cat([(p.detach() - b).abs().flatten() for p, b in zip(mats, before)])
    return loss.item(), gn.item(), float(mv.median()) / lr


def whole(peak, clip, steps=1000, seed=0):
    tr = C.load_bin("train"); perm = np.random.default_rng(seed).permutation((len(tr) - 1) // TS.T)
    model, opt = make(seed, peak); rows = []; t0 = time.time()
    for k in range(steps):
        lr = PT.lr_at(k, steps, peak, 300, "cosine")
        l, gn, _ = step(model, opt, batch_for(k, perm, tr), lr, clip)
        rows.append([k + 1, r(l, 5), r(gn, 4)])
    out = {"peak": peak, "clip": clip, "rows": rows, "heldout": r(heldout(model, False), 5), "wall_s": round(time.time() - t0, 1)}
    print("whole", peak, clip, out["heldout"], flush=True)
    return out


def injected(steps=1000, seed=0, peak=3e-3):
    tr = C.load_bin("train"); perm = np.random.default_rng(seed).permutation((len(tr) - 1) // TS.T)
    model, opt = make(seed, peak)
    lr = lambda k: PT.lr_at(k, steps, peak, 300, "cosine")
    for k in range(SPIKE_AT):
        step(model, opt, batch_for(k, perm, tr), lr(k))
    base = (copy.deepcopy(model.state_dict()), copy.deepcopy(opt.state_dict()))
    res = {}
    for name, factor, clip in [("none", 1.0, 1.0), ("spike_clipped", FACTOR, 1.0), ("spike_unclipped", FACTOR, None)]:
        model.load_state_dict(base[0]); opt.load_state_dict(base[1])
        rows = []
        for k in range(SPIKE_AT, SPIKE_AT + AFTER + 1):
            f, c = (factor, clip) if k == SPIKE_AT else (1.0, 1.0)
            l, gn, mv = step(model, opt, batch_for(k, perm, tr), lr(k), c, f)
            rows.append([k + 1, r(l, 5), r(gn, 4), r(mv, 4)])
        res[name] = {"rows": rows, "heldout": r(heldout(model, False), 5)}
        print("injected", name, res[name]["heldout"], flush=True)
    return res


if __name__ == "__main__":
    out = {"whole": [whole(p, c) for p in (3e-3, 1e-2) for c in (1.0, None)], "injected": injected(),
           "spike_at": SPIKE_AT + 1, "factor": FACTOR, "after": AFTER, "torch": torch.__version__}
    with open(os.path.join(TS.OUT, "spike.json"), "w") as f:
        json.dump(out, f)
    print("spike written", flush=True)
