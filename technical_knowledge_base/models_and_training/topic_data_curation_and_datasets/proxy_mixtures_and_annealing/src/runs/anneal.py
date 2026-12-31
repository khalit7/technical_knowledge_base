"""Lesson 12: an anneal on sparrow, with its control. One process, one seed:
  trunk     sparrow (the world's model, optimiser, batch and 160M-token budget) on FineWeb rows (web, qa, edu at their
            natural proportions, read by mixstream like every lesson-12 run), with a warmup-stable-decay schedule: warmup over the first 2% of steps, then the
            constant peak learning rate 2e-3 until 90% of the steps (step 4,394 of 4,882); measured there
  then three branches from that same state, each for the last 10% of steps (488 steps, 15,990,784 tokens):
  decay_old     learning rate falls linearly to 0, on the next FineWeb rows, none read by the trunk (the control)
  decay_new     learning rate falls linearly to 0, on the anneal mix: 40% edu, 30% wiki, 30% FineWeb rows (web, qa, edu at their
                natural proportions); its FineWeb rows, edu included, also start where the trunk stopped, so nothing is a repeat
  constant_old  learning rate stays at 2e-3, on the same tokens as decay_old (what the decay alone does)
Each branch starts from a copy of the model and optimiser state at the end of the trunk. Everything else as train.py.
Writes runs/anneal_s<seed>/result.json.
usage: DC_WORLD=~/kb_data/data/l12/w python -B anneal.py --seed 0   (card 1, under the gpu1 lock; about 14 minutes)"""
import argparse, copy, json, math, os, sys, time
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
sys.path.insert(0, W); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch, torch.nn.functional as F
import world, tokens, eval as E
from sparrow import Sparrow, SparrowConfig
from mixstream import mix_stream
assert world.ROOT.rstrip("/").endswith("l12/w"), world.ROOT
p = argparse.ArgumentParser(); p.add_argument("--seed", type=int, default=0); a = p.parse_args()
ANNEAL_MIX_EXTRA = {"edu": 0.40, "wiki": 0.30}                  # plus 30% FineWeb rows as they come
LR, B, TOKENS = 2e-3, 32, 160e6
t_start = time.time()
cfg = SparrowConfig(layers=10, width=640, heads=10)
torch.manual_seed(a.seed); np.random.seed(a.seed); torch.use_deterministic_algorithms(True)
torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
model = Sparrow(cfg).cuda(); cmodel = torch.compile(model)
T = cfg.ctx; steps = int(TOKENS // (B * T)); warm = max(1, steps // 50)
s90 = int(round(steps * 0.9)); n_dec = steps - s90
# one loader for trunk and branches (mixstream, as every lesson-12 run): FineWeb rows = web, qa, edu at their natural proportions
src = {s: os.path.getsize(world.path("tok", "src_" + s) + ".bin") // 2 for s in ("web", "qa", "edu", "wiki")}
fw = src["web"] + src["qa"] + src["edu"]
rows = {s: src[s] / fw for s in ("web", "qa", "edu")}
trunk, _, seen = mix_stream(rows, s90 * B * T + 1, a.seed)                      # what the trunk reads, and where it stopped in each source
ctl, _, _ = mix_stream(rows, n_dec * B * T + 1, a.seed, start=seen)              # the control's last 10%: the next, unseen FineWeb rows
# the anneal mix: 30% FineWeb rows at their own proportions, plus 40% edu and 30% wiki; every document unseen by the trunk
mix = {s: 0.30 * rows[s] for s in ("web", "qa", "edu")}; mix["wiki"] = 0.0
for s, w in ANNEAL_MIX_EXTRA.items(): mix[s] += w
new, new_epochs, _ = mix_stream(mix, n_dec * B * T + 1, a.seed, start=seen)
old = np.concatenate([trunk[:-1], ctl])                                          # trunk then control, as one stream
old = torch.from_numpy(old.astype(np.int32)).cuda(); new = torch.from_numpy(new.astype(np.int32)).cuda()
decay = [q for q in model.parameters() if q.dim() >= 2]; other = [q for q in model.parameters() if q.dim() < 2]
opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1}, {"params": other, "weight_decay": 0.0}], lr=LR, betas=(0.9, 0.95), eps=1e-8, fused=True)
bench = E.Bench()
log = dict(name=f"anneal_s{a.seed}", seed=a.seed, config=vars(cfg), weights=model.n_weights(), steps=steps, s90=s90, decay_steps=n_dec,
           tokens=steps * B * T, lr=LR, anneal_mix=mix, anneal_mix_epochs=new_epochs, losses={}, evals={})


def train(name, s_from, s_to, lr_of, data, offset):
    run, losses = 0.0, []
    for s in range(s_from, s_to):
        for g in opt.param_groups: g["lr"] = lr_of(s)
        x = data[(s - offset) * B * T:(s - offset + 1) * B * T + 1]
        with torch.autocast("cuda", torch.bfloat16):
            loss = F.cross_entropy(cmodel(x[:-1].view(B, T)).flatten(0, 1).float(), x[1:].long())
        loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        run += loss.detach()
        if (s + 1) % 50 == 0: losses.append([s + 1, round(float(run) / 50, 4)]); run = 0.0
        if name == "trunk" and (s + 1) in (steps // 4, steps // 2, 3 * steps // 4):
            r = bench.run(model); r["step"] = s + 1; log["evals"].setdefault("trunk", []).append(r)
    log["losses"][name] = losses
    r = bench.run(model); r["step"] = s_to; log["evals"].setdefault(name, []).append(r)
    print(name, s_to, "c4", round(r["bpb_c4_domains"], 4), "wiki", round(r["bpb_wikipedia"], 4), "edu", round(r["bpb_fineweb_edu"], 4), round(time.time() - t_start), "s", flush=True)


const = lambda s: LR * (s + 1) / warm if s < warm else LR
lin = lambda s: LR * (steps - s) / n_dec                              # step s90 -> LR, the last step -> LR / n_dec, then 0
t0 = time.time()
train("trunk", 0, s90, const, old, 0)
state = (copy.deepcopy(model.state_dict()), copy.deepcopy(opt.state_dict()))
for name, lr_of, data, offset in (("decay_old", lin, old, 0), ("decay_new", lin, new, s90), ("constant_old", const, old, 0)):
    model.load_state_dict(state[0]); opt.load_state_dict(state[1])
    train(name, s90, steps, lr_of, data, offset)
log["train_seconds"] = round(time.time() - t0); log["total_seconds"] = round(time.time() - t_start)
out = world.path("runs", log["name"]); os.makedirs(out, exist_ok=True)
json.dump(log, open(os.path.join(out, "result.json"), "w"), indent=0)
print("done", log["name"], log["total_seconds"], "s", flush=True)
