"""Continued pretraining of sparrow: start from the finished base model, train on a new domain with some replay.
usage (card 1, under the gpu1 lock; DC_WORLD=~/kb_data/data/l13/w):
  python cpt.py --budget 1380 ARM [ARM ...]
An ARM is  <domain>_r<replay %>_s<seed>[_<lr variant>]:
  domain   de (German pages: the strong shift) or wiki (English Wikipedia: the mild shift)
  replay   share of the budget's tokens taken from the base's own data (FineWeb rows), compute-equivalent:
           replay tokens replace new tokens, the total stays 30M tokens
  seed     data seed: the order of new pages, which replay rows, and how the two are interleaved (the model always
           starts from the same base weights)
  variant  none: re-warm to the base's peak, 2e-3 (linear over 2% of steps), cosine to a tenth (2e-4)
           lr6e-4: the same shape with a peak of 6e-4 (cosine to 6e-5)
           norewarm: no warmup, constant 2e-4 (the learning rate the base ended at)
The base: world runs/fineweb_s0/model.pt (FineWeb rows, 160M tokens, seed 0, AdamW lr 2e-3 cosine to 2e-4).
Its optimizer state was not kept, so every arm starts AdamW fresh (moments at zero), as Ibrahim et al. also do.
Writes runs/base/result.json (the base itself, measured once) and runs/<arm>/result.json; an arm already done is skipped;
stops before an arm that would not finish inside --budget seconds (the queue runs the rest in its next hold)."""
import argparse, json, math, os, sys, time
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world"))
import world, eval as E, tokenizer as TK
from sparrow import Sparrow, SparrowConfig

TOKENS = 30_000_000; B, T = 32, 1024; STEPS = TOKENS // (B * T)         # 915 steps = 29,982,720 tokens
EVALS = 6
REFS = ["c4_domains", "web_heldout", "wikipedia", "fineweb_edu", "german_heldout"]
TESTS = ["hellaswag", "arc_easy", "piqa", "sciq"]
BASE = os.path.expanduser("~/kb_data/data/world/runs/fineweb_s0/model.pt")
DOMAIN = {"de": "german", "wiki": "wiki"}

p = argparse.ArgumentParser(); p.add_argument("arms", nargs="+"); p.add_argument("--budget", type=float, default=1380)
p.add_argument("--dry", action="store_true", help="CPU check of the data streams only")
a = p.parse_args()
assert world.ROOT.endswith("l13/w"), "set DC_WORLD=~/kb_data/data/l13/w"
t_start = time.time()


def parse(arm):
    parts = arm.split("_"); dom, r, s = parts[0], parts[1], parts[2]
    assert dom in DOMAIN and r[0] == "r" and s[0] == "s"
    var = parts[3] if len(parts) > 3 else "rewarm"
    assert var in ("rewarm", "lr6e-4", "norewarm")
    return dict(domain=DOMAIN[dom], replay=int(r[1:]) / 100, seed=int(s[1:]), variant=var)


def docs(name, seed, n_tokens, exclude=None):
    """Whole documents of tok/<name> in a seeded order until n_tokens (reshuffled at each pass, as tokens.stream);
    returns a list of token arrays (the last one cut) and the epochs used."""
    data = np.memmap(world.path("tok", name) + ".bin", dtype=np.uint16, mode="r")
    starts = np.fromfile(world.path("tok", name) + ".idx", dtype=np.int64)
    ok = np.ones(len(starts) - 1, bool)
    if exclude is not None: ok[exclude] = False
    usable = int(np.diff(starts)[ok].sum())
    rng, out, have = np.random.default_rng(seed), [], 0
    while have < n_tokens:
        for d in rng.permutation(len(starts) - 1):
            if not ok[d]: continue
            piece = np.asarray(data[starts[d]:starts[d + 1]]); need = n_tokens - have
            out.append(piece[:need]); have += min(len(piece), need)
            if have >= n_tokens: break
    return out, n_tokens / usable


def stream(cfg):
    n = STEPS * B * T + 1
    n_old = int(round(cfg["replay"] * n)); n_new = n - n_old
    new, ep_new = docs(cfg["domain"], cfg["seed"], n_new)
    old, ep_old = (docs("fineweb", 1000 + cfg["seed"], n_old, np.load(world.path("work", "fineweb_excluded.npy")))
                   if n_old else ([], 0.0))
    pieces = [(0, x) for x in new] + [(1, x) for x in old]
    order = np.random.default_rng(2000 + cfg["seed"]).permutation(len(pieces))   # replay pages spread through the run
    seq = np.concatenate([pieces[i][1] for i in order]); src = np.concatenate([np.full(len(pieces[i][1]), pieces[i][0], np.int8) for i in order])
    assert len(seq) == n
    return seq, dict(new_tokens=n_new, replay_tokens=n_old, epochs_new=round(ep_new, 3), epochs_replay=round(ep_old, 4),
                     replay_share_measured=round(float(src[:-1].mean()), 4),
                     replay_share_by_tenth=[round(float(x.mean()), 4) for x in np.array_split(src[:-1], 10)])   # is the old data spread through the run?


PROMPTS = ["The best way to learn a new language is", "Our company was founded in", "Die Stadt liegt am"]


@torch.inference_mode()
def samples(model, n=40):
    try: return _samples(model, n)
    except Exception as e: model.train(); return {"error": repr(e)}


@torch.inference_mode()
def _samples(model, n):
    """Three short continuations per prompt: sampling at temperature 0.7 from the 40 likeliest tokens, generator seed 0
    (the same draws for every model), so the base and each arm can be read side by side."""
    tok = TK.load(); model.eval(); out = {}
    g = torch.Generator(device="cuda"); g.manual_seed(0)
    for pr in PROMPTS:
        outs = []
        for _ in range(3):
            ids = torch.tensor([[TK.EOT] + tok.encode(pr).ids], device="cuda")
            for _ in range(n):
                with torch.autocast("cuda", torch.bfloat16):
                    lg = model(ids)[0, -1].float() / 0.7
                v, ix = lg.topk(40); nxt = ix[torch.multinomial(torch.softmax(v, -1), 1, generator=g)]
                ids = torch.cat([ids, nxt.view(1, 1)], 1)
            outs.append(tok.decode(ids[0, 1:].tolist()))
        out[pr] = outs
    model.train(); return out


def lr_at(cfg, s):
    if cfg["variant"] == "norewarm": return 2e-4
    peak = 6e-4 if cfg["variant"] == "lr6e-4" else 2e-3
    warm = max(1, STEPS // 50)
    if s < warm: return peak * (s + 1) / warm
    return peak * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (s - warm) / (STEPS - warm))))


if a.dry:
    for arm in a.arms:
        seq, st = stream(parse(arm)); print(arm, len(seq), st, flush=True)
    sys.exit(0)

torch.use_deterministic_algorithms(True)
torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
cfg_m = SparrowConfig(layers=10, width=640, heads=10)
model = Sparrow(cfg_m).cuda()
base_sd = {k: v.float() for k, v in torch.load(BASE, map_location="cuda").items()}
model.load_state_dict(base_sd)
bench = E.Bench(tests=TESTS, refs=REFS)
print(f"bench built {time.time() - t_start:.0f}s", flush=True)
os.makedirs(world.path("runs", "base"), exist_ok=True)
if not os.path.exists(world.path("runs", "base", "result.json")):
    r = bench.run(model); r["step"] = 0; r["tokens"] = 0
    json.dump(dict(name="base", source=BASE, evals=[r], final=r, samples=samples(model)), open(world.path("runs", "base", "result.json"), "w"), indent=0)
    print("base", json.dumps({k: round(v, 4) for k, v in r.items()}), flush=True)
base_eval = json.load(open(world.path("runs", "base", "result.json")))["final"]
cmodel = torch.compile(model)
arm_seconds = None
for arm in a.arms:
    out = world.path("runs", arm)
    if os.path.exists(os.path.join(out, "result.json")): print("skip", arm, flush=True); continue
    left = a.budget - (time.time() - t_start)
    if arm_seconds and left < 1.15 * arm_seconds: print("stop: no time for", arm, flush=True); break
    t0 = time.time(); cfg = parse(arm)
    torch.manual_seed(cfg["seed"])
    with torch.no_grad():
        for k, v in model.state_dict().items(): v.copy_(base_sd[k])
    seq, st = stream(cfg)
    data = torch.from_numpy(seq.astype(np.int32)).cuda()
    decay = [q for q in model.parameters() if q.dim() >= 2]; other = [q for q in model.parameters() if q.dim() < 2]
    opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1}, {"params": other, "weight_decay": 0.0}],
                            lr=lr_at(cfg, 0), betas=(0.9, 0.95), eps=1e-8, fused=True)
    eval_at = sorted({int(round(STEPS * (k + 1) / EVALS)) for k in range(EVALS)})
    log = dict(name=arm, **cfg, base=BASE, tokens=STEPS * B * T, steps=STEPS, batch_tokens=B * T, **st,
               lrs=[[s, lr_at(cfg, s)] for s in range(0, STEPS, 25)], losses=[], evals=[dict(base_eval, step=0, tokens=0)])
    run_loss = 0.0
    for s in range(STEPS):
        for g in opt.param_groups: g["lr"] = lr_at(cfg, s)
        x = data[s * B * T: (s + 1) * B * T + 1]
        with torch.autocast("cuda", torch.bfloat16):
            loss = F.cross_entropy(cmodel(x[:-1].view(B, T)).flatten(0, 1).float(), x[1:].long())
        loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        run_loss += loss.detach()
        if (s + 1) % 25 == 0: log["losses"].append([s + 1, round(float(run_loss) / 25, 4)]); run_loss = 0.0
        if (s + 1) in eval_at:
            r = bench.run(model); r["step"] = s + 1; r["tokens"] = (s + 1) * B * T; log["evals"].append(r)
            print(arm, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    log["final"] = log["evals"][-1]; log["samples"] = samples(model); log["seconds"] = round(time.time() - t0)
    os.makedirs(out, exist_ok=True); json.dump(log, open(os.path.join(out, "result.json"), "w"), indent=0)
    arm_seconds = time.time() - t0
    print("done", arm, log["seconds"], "s", flush=True)
    del data, opt
print("all done", round(time.time() - t_start), "s", flush=True)
