"""Lesson 12: the swarm. Many tiny proxies of sparrow, each trained on one mix of the four sources, each measured.
The mixes are in work/swarm_mixes.json (plan_swarm.py: 40 drawn from a flat Dirichlet, plus natural shares, equal weights and
web only). Every proxy has the same shape (4 layers, width 128, 2 heads: 2,950,272 weights with the tied embedding, 853,120 without it), the same
seed for its weights, the same schedule as sparrow (AdamW, warmup over 2% of steps, cosine to a tenth) and reads 25M tokens;
only the mix changes. Measured with the world's evaluation (eval.py, unchanged): bits per byte on three reference sets, seven tests.
One model is compiled once and re-initialised for every proxy. A proxy already done (runs/proxy_<k>/result.json) is skipped;
the script stops before a proxy that would not end within --budget seconds, so one call fits one lock hold.
25M tokens at 32 x 1,024 per step is 762 steps (24,969,216 tokens).
--best (after fit.py): one more proxy, on the chosen mix, so the check compares measured proxies with measured proxies.
usage: DC_WORLD=~/kb_data/data/l12/w python -B swarm.py --budget 1260 [--best]   (card 1, under the gpu1 lock)"""
import argparse, json, math, os, sys, time
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
sys.path.insert(0, W); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch, torch.nn.functional as F
import world, eval as E
from sparrow import Sparrow, SparrowConfig
from mixstream import mix_stream
assert world.ROOT.rstrip("/").endswith("l12/w"), world.ROOT
p = argparse.ArgumentParser(); p.add_argument("--budget", type=float, default=1260); p.add_argument("--only", default=None)
p.add_argument("--seed", type=int, default=0, help="seed of the weights and the data order; >0 writes proxy_<name>_s<seed> (the proxies' own seed spread)")
p.add_argument("--best", action="store_true", help="train one proxy on the mix fit.py chose (work/fit.json), named proxy_best")
a = p.parse_args()
WORK = os.path.expanduser("~/kb_data/data/l12/work")
mixes = json.load(open(os.path.join(WORK, "swarm_mixes.json")))
if a.only and "best" in a.only.split(","): mixes = mixes + [{"name": "best", "kind": "chosen", "weights": json.load(open(os.path.join(WORK, "fit.json")))["best_mix"]}]
if a.best: mixes = [{"name": "best", "kind": "chosen", "weights": json.load(open(os.path.join(WORK, "fit.json")))["best_mix"]}]
TOKENS, B, LR, SEED = 25_000_000, 32, 3e-3, a.seed
t_start = time.time()
torch.use_deterministic_algorithms(True); torch.backends.cuda.matmul.allow_tf32 = True
cfg = SparrowConfig(layers=4, width=128, heads=2)
model = Sparrow(cfg).cuda(); cmodel = torch.compile(model)
T = cfg.ctx; steps = TOKENS // (B * T); warm = max(1, steps // 50)
lr_at = lambda s: LR * (s + 1) / warm if s < warm else LR * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (s - warm) / (steps - warm))))
bench = E.Bench()
print("bench built", round(time.time() - t_start), "s; weights", model.n_weights(), flush=True)


def reinit():
    torch.manual_seed(SEED)
    model.apply(model._init)
    for b in model.blocks:
        torch.nn.init.normal_(b.out.weight, std=0.02 / math.sqrt(2 * cfg.layers)); torch.nn.init.normal_(b.down.weight, std=0.02 / math.sqrt(2 * cfg.layers))
        b.n1.reset_parameters(); b.n2.reset_parameters()
    model.norm.reset_parameters()


last = None
for m in mixes:
    if a.only and m["name"] not in a.only.split(","): continue
    out = world.path("runs", "proxy_" + m["name"] + (f"_s{SEED}" if SEED else ""))
    if os.path.exists(os.path.join(out, "result.json")): continue
    if last and time.time() - t_start + last * 1.15 > a.budget: print("budget reached", flush=True); break
    t0 = time.time(); reinit()
    decay = [q for q in model.parameters() if q.dim() >= 2]; other = [q for q in model.parameters() if q.dim() < 2]
    opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1}, {"params": other, "weight_decay": 0.0}], lr=LR, betas=(0.9, 0.95), eps=1e-8, fused=True)
    data, epochs, _ = mix_stream(m["weights"], steps * B * T + 1, SEED)
    data = torch.from_numpy(data.astype(np.int32)).cuda()
    losses, run = [], 0.0
    for s in range(steps):
        for g in opt.param_groups: g["lr"] = lr_at(s)
        x = data[s * B * T:(s + 1) * B * T + 1]
        with torch.autocast("cuda", torch.bfloat16):
            loss = F.cross_entropy(cmodel(x[:-1].view(B, T)).flatten(0, 1).float(), x[1:].long())
        loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        run += loss.detach()
        if (s + 1) % 50 == 0: losses.append([s + 1, round(float(run) / 50, 4)]); run = 0.0
    r = bench.run(model)
    os.makedirs(out, exist_ok=True)
    res = dict(name=m["name"], kind=m["kind"], weights=m["weights"], epochs={k: round(v, 4) for k, v in epochs.items()},
               config=vars(cfg), weights_count=model.n_weights(), tokens=steps * B * T, steps=steps, lr=LR, seed=SEED,
               losses=losses, final=r, seconds=round(time.time() - t0, 1))
    json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=0)
    last = time.time() - t0
    print(m["name"], {k: round(v, 3) for k, v in m["weights"].items()}, "c4", round(r["bpb_c4_domains"], 4), round(last), "s", flush=True)
print("swarm call done", round(time.time() - t_start), "s", flush=True)
