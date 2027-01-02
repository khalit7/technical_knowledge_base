"""l5_path3.py: section 7's stand-ins (review round 2). Denoising only: the whole name after block 3 copied from the clean
run into the corrupted run, blocks 4 to 6's feed-forward outputs (blocks.3..5.hook_mlp_out) held at a stand-in value.
Usage: python3 l5_path3.py <ckpt> <raw l5_patch.json (pairs)> <out.json> [--limit N]
Stand-ins, on the scored sequence (target prompt plus the town, teacher-forced):
  zero_all   every position set to zero
  mean_all   every position set to the mean over 20 (at least 5; pairs with fewer are left out) other people's outputs (same prompt length, towns other than both of
             the pair's; random.Random(6100 + person id)), each run on its own prompt followed by the same town pieces
  mean_name  the mean stand-in at the name's positions only
  mean_read  the mean stand-in where the town is predicted (" of" and the town's pieces but the last)
  mean_mid   control (review round 4): the mean stand-in at " lives in the town" only
  base       the corrupted run, no patch (for the shares; the clean run is scored too)
Scores: whole-town log-probability of both towns [log P(clean town), log P(corrupted town)]."""
import argparse, json, os, random, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_grad_enabled(False); torch.set_num_threads(int(os.environ.get("L5_THREADS", "8")))
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
ap = argparse.ArgumentParser(); ap.add_argument("ckpt"); ap.add_argument("raw"); ap.add_argument("out")
ap.add_argument("--limit", type=int, default=0); A = ap.parse_args()
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TPL = dict(F["templates"])["town"][0]
M = load(A.ckpt, "cpu"); NL = M.cfg.n_layers
people = F["people"]; byid = {p["id"]: p for p in people}
raw = json.load(open(A.raw)); pairs = raw["pairs"][:A.limit or None]; right = set(raw["right"])
R3 = "blocks.2.hook_resid_post"; LATE = [f"blocks.{b}.hook_mlp_out" for b in range(3, NL)]


def enc(s): return T.encode(s).ids


def prompt(p):
    pre = TPL.split("{a}")[0].rstrip()
    return [0] + enc(pre.format(p=p["name"])), enc(" " + p["town"])


def cache(batch, names):
    out = {}
    def keep(x, hook): out[hook.name] = x.clone()
    M.run_with_hooks(torch.tensor(batch), fwd_hooks=[(n, keep) for n in names])
    return out


def score(ids, n, ans, hooks=()):
    lp = M.run_with_hooks(torch.tensor([ids]), fwd_hooks=list(hooks))[0].log_softmax(-1)
    return float(sum(lp[n - 1 + j, a] for j, a in enumerate(ans)))


def setter(pos, vals):
    def f(x, hook): x[0, pos] = vals[pos]; return x
    return f


res = []
for k, pr in enumerate(pairs):
    c, r = byid[pr["c"]], byid[pr["r"]]
    qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc); nm = len(enc(c["name"])); name = list(range(1, 1 + nm))
    cand = [p for p in people if p["id"] not in (c["id"], r["id"]) and len(prompt(p)[0]) == n and p["town"] not in (c["town"], r["town"])]
    others = random.Random(6100 + c["id"]).sample(cand, min(20, len(cand)))
    if len(others) < 5: continue                  # a few rare name lengths: too few other people for a mean; left out
    src = cache([qc], [R3])[R3][0]
    name_h = (R3, setter(name, src))
    row = dict(c=c["id"], r=r["id"], n_others=len(others))
    for ai, ans in enumerate((ac, ar)):
        ids = qt = qr + ans[:-1]; L = len(ids)
        mean = {h: v.mean(0) for h, v in cache([prompt(o)[0] + ans[:-1] for o in others], LATE).items()}
        zero = {h: torch.zeros_like(v) for h, v in mean.items()}
        def held(pos, vals): return [name_h] + [(h, setter(pos, vals[h])) for h in LATE]
        runs = dict(base=[], clean=None, zero_all=held(list(range(L)), zero), mean_all=held(list(range(L)), mean),
                    mean_name=held(name, mean), mean_read=held(list(range(n - 1, L)), mean),
                    mean_mid=held(list(range(nm + 1, nm + 5)), mean))
        for key, hooks in runs.items():
            v = score(qc + ans[:-1], n, ans) if key == "clean" else score(ids, n, ans, hooks)
            row.setdefault(key, []).append(round(v, 4))
    res.append(row)
    if k % 50 == 0: print(k, "/", len(pairs), flush=True)
json.dump(dict(ckpt=A.ckpt, raw=A.raw, res=res), open(A.out, "w"))
print("wrote", A.out)
