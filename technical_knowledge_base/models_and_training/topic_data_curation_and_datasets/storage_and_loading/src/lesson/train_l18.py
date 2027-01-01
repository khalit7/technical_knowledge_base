"""Lesson 18's copy of the world's train.py with one change: how documents become training windows (--pack).
Everything else is the world's: model, optimiser, schedule, batch 32 x 1,024, 4,882 steps for 160M positions, seeds,
the evaluation (bits per byte with every reference document scored alone from position 0, and the seven tests).
  --pack pad      arm (a): one document per window plus padding (loss on real tokens only)
  --pack docmask  arm (c): the world's concatenated stream, document mask and positions reset at each document
  --pack bestfit  arm (d): Best-Fit Decreasing packing, document mask and reset positions
  --pack concat   arm (b) rebuilt here only for the speed bench and to check this copy against the world run
Arm (b), concatenation with a causal mask, is the world's own runs fineweb_s0 and fineweb_s1 (train.py unchanged).
FIXED COMPUTE: every arm runs the same 4,882 steps of 32 windows x 1,024 positions; padding positions are computed and
wasted. Logs real (non-padding) target tokens and wall time, so real tokens per second can be compared.
usage: DC_WORLD=~/kb_data/data/l18/w python -B train_l18.py --pack docmask --recipe fineweb --seed 0 --tokens 160e6 --evals 8"""
import argparse, json, math, os, sys, time
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch, torch.nn.functional as F
from docmask import DocSparrow, SparrowConfig, block_mask_for, W
import world, tokens, eval as E
import pack

p = argparse.ArgumentParser()
p.add_argument("--recipe", required=True); p.add_argument("--seed", type=int, default=0)
p.add_argument("--pack", required=True, choices=["pad", "docmask", "bestfit", "concat"])
p.add_argument("--tokens", type=float, default=160e6); p.add_argument("--batch", type=int, default=32)
p.add_argument("--lr", type=float, default=2e-3); p.add_argument("--evals", type=int, default=8)
p.add_argument("--save", action="store_true"); p.add_argument("--name", default=None)
p.add_argument("--stop-after", type=int, default=0, help="stop after this many steps (timing bench); no eval")
a = p.parse_args()
assert world.ROOT.rstrip("/").endswith("l18/w"), "run with DC_WORLD=~/kb_data/data/l18/w"
name = a.name or f"l18_{a.pack}_s{a.seed}"; out = world.path("runs", name); os.makedirs(out, exist_ok=True)
t_start = time.time()
cfg = SparrowConfig(layers=10, width=640, heads=10)
torch.manual_seed(a.seed); np.random.seed(a.seed); torch.use_deterministic_algorithms(True)
torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
model = DocSparrow(cfg).cuda()
B, T = a.batch, cfg.ctx; steps = int(a.tokens // (B * T)); nW = steps * B
stats = {}
if a.pack in ("docmask", "concat"):                         # the world's stream, cut exactly as train.py cuts it
    data, epochs = tokens.stream(a.recipe, steps * B * T + 1, a.seed)
    x = data.astype(np.int16)
    inp = x[:-1].reshape(nW, T); tgt = x[1:].reshape(nW, T)
    seg = pack.concat_seg(inp) if a.pack == "docmask" else None   # concat: timing bench and a check against the world run
else:
    tok = np.memmap(world.path("tok", a.recipe) + ".bin", dtype=np.uint16, mode="r")
    st = np.fromfile(world.path("tok", a.recipe) + ".idx", dtype=np.int64)
    if a.pack == "pad":
        inp, tgt, seg = pack.pad(tok, st, nW, T, a.seed)
    else:
        inp, tgt, seg, stats = pack.bestfit(tok, st, nW, T, a.seed)
    epochs = None
real = int((tgt >= 0).sum()); stats.update(real_targets=real, positions=nW * T, real_share=real / (nW * T))
print(json.dumps(stats), flush=True)
inp_g = torch.from_numpy(inp).cuda(); tgt_g = torch.from_numpy(tgt).cuda()
seg_g = torch.from_numpy(seg).cuda() if seg is not None else None
decay = [p_ for n, p_ in model.named_parameters() if p_.dim() >= 2]
other = [p_ for n, p_ in model.named_parameters() if p_.dim() < 2]
opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1}, {"params": other, "weight_decay": 0.0}],
                        lr=a.lr, betas=(0.9, 0.95), eps=1e-8, fused=True)
warm = max(1, steps // 50)
lr_at = lambda s: a.lr * (s + 1) / warm if s < warm else a.lr * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (s - warm) / (steps - warm))))
cmodel = torch.compile(model)
bench = E.Bench() if not a.stop_after else None; t_bench = time.time() - t_start
eval_at = sorted({int(round(steps * (k + 1) / a.evals)) for k in range(a.evals)})
log = dict(name=name, recipe=a.recipe, pack=a.pack, seed=a.seed, data_seed=a.seed, config=vars(cfg), weights=model.n_weights(),
           tokens=nW * T, steps=steps, batch_tokens=B * T, lr=a.lr, recipe_tokens=tokens.size(a.recipe),
           epochs=None if epochs is None else round(epochs, 3), pack_stats=stats, losses=[], evals=[], step_times=[])
t0 = time.time(); run_loss = 0.0; t_mark = time.time()
for s in range(steps):
    for g in opt.param_groups: g["lr"] = lr_at(s)
    xi = inp_g[s * B:(s + 1) * B].long(); yt = tgt_g[s * B:(s + 1) * B].long()
    with torch.autocast("cuda", torch.bfloat16):
        if seg_g is None:
            logits = cmodel(xi)
        else:
            sg = seg_g[s * B:(s + 1) * B].long()
            logits = cmodel(xi, sg, block_mask_for(sg), "flex")
        loss = F.cross_entropy(logits.flatten(0, 1).float(), yt.flatten(), ignore_index=-1)
    loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
    run_loss += loss.detach()
    if (s + 1) % 50 == 0:
        log["losses"].append([s + 1, round(float(run_loss) / 50, 4)]); run_loss = 0.0
        log["step_times"].append([s + 1, round(time.time() - t_mark, 3)]); t_mark = time.time()
    if a.stop_after and s + 1 >= a.stop_after:
        break
    if (s + 1) in eval_at:
        te = time.time(); r = bench.run(model); r["step"] = s + 1; r["tokens"] = (s + 1) * B * T; log["evals"].append(r)
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True); t_mark += time.time() - te
    if (s + 1) % 1000 == 0: print(f"step {s+1}/{steps} loss {log['losses'][-1][1]} {time.time()-t0:.0f}s", flush=True)
log["train_seconds"] = round(time.time() - t0); log["total_seconds"] = round(time.time() - t_start); log["bench_build_seconds"] = round(t_bench)
if log["evals"]: log["final"] = log["evals"][-1]
json.dump(log, open(os.path.join(out, "result.json"), "w"), indent=0)
if a.save: torch.save({k: v.to(torch.bfloat16) for k, v in model.state_dict().items()}, os.path.join(out, "model.pt"))
print("done", name, log["train_seconds"], "s train,", log["total_seconds"], "s total", flush=True)
