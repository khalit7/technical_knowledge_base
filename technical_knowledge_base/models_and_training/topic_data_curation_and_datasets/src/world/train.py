"""Train sparrow on one recipe at fixed compute and measure it.
usage: train.py --recipe first --seed 0 [--tokens 150e6] [--evals 8] [--save]
Writes runs/<recipe>_s<seed>/result.json under $DC_WORLD: config, losses every 50 steps, evaluations.
Run on card 1 under the gpu1 lock (scripts/gpu_run.sh)."""
import argparse, json, math, os, time
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")      # with the next lines: same seed, same run, bit for bit
import numpy as np, torch, torch.nn.functional as F
import world, tokens, eval as E
from sparrow import Sparrow, SparrowConfig

p = argparse.ArgumentParser()
p.add_argument("--recipe", required=True); p.add_argument("--seed", type=int, default=0)
p.add_argument("--data-seed", type=int, default=None, help="data order seed (default: --seed)")
p.add_argument("--tokens", type=float, default=150e6); p.add_argument("--batch", type=int, default=32)
p.add_argument("--lr", type=float, default=2e-3); p.add_argument("--evals", type=int, default=1, help="evaluations, evenly spaced, the last at the end")
p.add_argument("--save", action="store_true"); p.add_argument("--name", default=None)
p.add_argument("--layers", type=int, default=10); p.add_argument("--width", type=int, default=640)
a = p.parse_args()
name = a.name or f"{a.recipe}_s{a.seed}"; out = world.path("runs", name); os.makedirs(out, exist_ok=True)
t_start = time.time()
cfg = SparrowConfig(layers=a.layers, width=a.width, heads=a.width // 64)
torch.manual_seed(a.seed); np.random.seed(a.seed); torch.use_deterministic_algorithms(True)
torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
model = Sparrow(cfg).cuda()
B, T = a.batch, cfg.ctx; steps = int(a.tokens // (B * T))
data, epochs = tokens.stream(a.recipe, steps * B * T + 1, a.seed if a.data_seed is None else a.data_seed)
data = torch.from_numpy(data.astype(np.int32)).cuda()
decay = [p_ for n, p_ in model.named_parameters() if p_.dim() >= 2]
other = [p_ for n, p_ in model.named_parameters() if p_.dim() < 2]
opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1}, {"params": other, "weight_decay": 0.0}],
                        lr=a.lr, betas=(0.9, 0.95), eps=1e-8, fused=True)
warm = max(1, steps // 50)
lr_at = lambda s: a.lr * (s + 1) / warm if s < warm else a.lr * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (s - warm) / (steps - warm))))
cmodel = torch.compile(model)
bench = E.Bench(); t_bench = time.time() - t_start
eval_at = sorted({int(round(steps * (k + 1) / a.evals)) for k in range(a.evals)})
log = dict(name=name, recipe=a.recipe, seed=a.seed, data_seed=a.seed if a.data_seed is None else a.data_seed,
           config=vars(cfg), weights=model.n_weights(), tokens=steps * B * T, steps=steps, batch_tokens=B * T,
           lr=a.lr, recipe_tokens=tokens.size(a.recipe), epochs=round(epochs, 3), losses=[], evals=[])
t0 = time.time(); run_loss = 0.0
for s in range(steps):
    for g in opt.param_groups: g["lr"] = lr_at(s)
    x = data[s * B * T: (s + 1) * B * T + 1]
    inp, tgt = x[:-1].view(B, T), x[1:].view(B, T)
    with torch.autocast("cuda", torch.bfloat16):
        loss = F.cross_entropy(cmodel(inp).flatten(0, 1).float(), tgt.flatten().long())
    loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
    run_loss += loss.detach()
    if (s + 1) % 50 == 0:
        log["losses"].append([s + 1, round(float(run_loss) / 50, 4)]); run_loss = 0.0
    if (s + 1) in eval_at:
        r = bench.run(model); r["step"] = s + 1; r["tokens"] = (s + 1) * B * T; log["evals"].append(r)
        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    if (s + 1) % 1000 == 0: print(f"step {s+1}/{steps} loss {log['losses'][-1][1]} {time.time()-t0:.0f}s", flush=True)
log["train_seconds"] = round(time.time() - t0); log["total_seconds"] = round(time.time() - t_start); log["bench_build_seconds"] = round(t_bench)
log["final"] = log["evals"][-1]
json.dump(log, open(os.path.join(out, "result.json"), "w"), indent=0)
if a.save: torch.save({k: v.to(torch.bfloat16) for k, v in model.state_dict().items()}, os.path.join(out, "model.pt"))
print("done", name, log["train_seconds"], "s train,", log["total_seconds"], "s total", flush=True)
