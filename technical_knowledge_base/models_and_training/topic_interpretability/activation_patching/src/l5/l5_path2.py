"""l5_path2.py: section 7's path patch redone after review round 1, with its controls, and section 5's noise control.
Usage: python3 l5_path2.py <ckpt> <raw l5_patch.json (for its pairs and noise scale)> <out.json> [--limit N]

Path patch (both directions). The whole name after block 3 (TransformerLens blocks.2.hook_resid_post) is copied from the
source run into the target run; the feed-forward outputs of blocks 4 to 6 (blocks.3..5.hook_mlp_out) are held at fixed
values at chosen positions. Unlike l5_patch.py, the held values come from the target's own run on the very sequence that is
scored (prompt plus the teacher-forced town), so "everywhere" includes the positions that predict the town's later pieces.
  open       no feed-forward output held (lesson 0's patch)
  name       held at the name's positions
  readout    held at the positions that predict the town: " of" and the town's own pieces but the last
  all        held at every position
  only_mlp   no name copied; only blocks 4-6's feed-forward outputs at the name copied from the source run
Controls.
  ctl_mid    held at " lives in the town" only, where nothing about the name needs to pass: should change nothing
  ctl_third  (pairs with a third person only) held everywhere, but at the values of a third person's run (same token count, another town, teacher-forced on
             the same town pieces): the held values are a person's, not neutral; does it matter whose?
Noise control (section 5): noise of the same size (raw["nu"]) added to " lives in the town" instead of the name, 5 draws
(torch.Generator seeded 8000 + person id); P(clean town) under that noise, as a share of the clean P.
All scores are teacher-forced log-probabilities of the whole town, both towns, so shares can use P or LD (l5_condense.py)."""
import argparse, json, math, os, random, sys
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
raw = json.load(open(A.raw)); pairs = raw["pairs"][:A.limit or None]; right = set(raw["right"]); NU = raw["nu"]
R3 = "blocks.2.hook_resid_post"; LATE = [f"blocks.{b}.hook_mlp_out" for b in range(3, NL)]


def enc(s): return T.encode(s).ids


def prompt(p):
    pre = TPL.split("{a}")[0].rstrip()
    return [0] + enc(pre.format(p=p["name"])), enc(" " + p["town"])


def cache(ids, names):
    out = {}
    def keep(x, hook): out[hook.name] = x[0].clone()
    M.run_with_hooks(torch.tensor([ids]), fwd_hooks=[(n, keep) for n in names])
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
    mid = list(range(nm + 1, nm + 5))                      # " lives in the town"
    cand = [p for p in people if p["id"] in right and p["id"] not in (c["id"], r["id"]) and len(prompt(p)[0]) == n
            and p["town"] not in (c["town"], r["town"])]
    third = random.Random(6000 + c["id"]).choice(cand) if cand else None      # a few name lengths have no third person
    q3 = prompt(third)[0] if third else None
    row = dict(c=c["id"], r=r["id"], third=third["id"] if third else None, rung=c["rung"], n=n, nm=nm)
    for d, (qs, qt) in (("denoise", (qc, qr)), ("noise", (qr, qc))):
        src = cache(qs, [R3] + LATE)
        out = {}
        for ai, ans in enumerate((ac, ar)):
            ids = qt + ans[:-1]; L = len(ids)
            own = cache(ids, LATE); oth = cache(q3 + ans[:-1], LATE) if q3 else None
            name_h = (R3, setter(name, src[R3]))
            def held(pos, vals=own): return [name_h] + [(h, setter(pos, vals[h])) for h in LATE]
            runs = dict(base=[], open=[name_h], name=held(name), readout=held(list(range(n - 1, L))), all=held(list(range(L))),
                        only_mlp=[(h, setter(name, src[h])) for h in LATE], ctl_mid=held(mid))
            if oth: runs["ctl_third"] = held(list(range(L)), oth)
            for key, hooks in runs.items(): out.setdefault(key, []).append(round(score(ids, n, ans, hooks), 4))
        row[d] = out                                        # key -> [log P(clean town), log P(corrupted town)]
    gen = torch.Generator().manual_seed(8000 + c["id"]); ps = []
    for _ in range(5):
        z = torch.randn(len(mid), M.cfg.d_model, generator=gen) * NU
        def add(x, hook, z=z): x[:, mid] = x[:, mid] + z; return x
        ps.append(math.exp(score(qc + ac[:-1], n, ac, [("hook_embed", add)])))
    row["noise_mid_p"] = sum(ps) / len(ps)
    res.append(row)
    if k % 50 == 0: print(k, "/", len(pairs), flush=True)
json.dump(dict(ckpt=A.ckpt, raw=A.raw, res=res), open(A.out, "w"))
print("wrote", A.out)
