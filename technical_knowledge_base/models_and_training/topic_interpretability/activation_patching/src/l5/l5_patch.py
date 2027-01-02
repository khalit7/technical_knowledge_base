"""l5_patch.py: lesson 5's patching runs on magpie (one seed, one checkpoint per call). 32-bit, no gradients.

Usage: $IT_WORLD/venv/bin/python l5_patch.py <checkpoint.pt> <out.json> [--device cuda] [--limit N] [--pairs pairs.json]
                                             [--pair-seed 5000] [--skip-gn] [--only-pairs]

Prompt: template 0 of the town relation, "<name> lives in the town of", after id 0 (<|endoftext|>), as lesson 0.
Pairs (symmetric token replacement, STR): for every person c this checkpoint answers right (greedy: every piece of the town
is the argmax, teacher-forced), a partner r drawn with random.Random(pair_seed + c) among people answered right with the same
number of prompt tokens and another town. --pairs reuses the pairs of another run (the untrained control).

Measures, whole towns, teacher-forced: lc = log P(c's town), lr = log P(r's town), each the sum of the log-probabilities of
all the town's pieces after the prompt. Two metrics: the probability P = exp(lc), and the logit difference LD = lc - lr
(for a one-token answer this is exactly logit(c's token) - logit(r's token): the softmax's normaliser cancels).

What is patched (every patch is "put the source run's value at these hooks and positions, recompute the rest"):
  resid    the residual stream before block 1 (hook blocks.0.hook_resid_pre) and after each block b = 1..6
           (blocks.{b-1}.hook_resid_post), one prompt position at a time: grid [7, n]
  name     every piece of the name at once, the same 7 places: [7]
  attn, mlp  the output of block b's attention / feed-forward layer at one position, window 1 (block b alone) and
           window 3 (blocks b-1, b, b+1 together, clipped at the ends): [6, n] each
  path     the whole name after block 3, with later feed-forward outputs (blocks 4, 5, 6) held at the target run's
           ORIGINAL values (i.e. not recomputed from the patched stream) at: the name's positions, " of", every position
Directions: denoise = source clean, target corrupted (is it enough?); noise = source corrupted, target clean (is it needed?).
Gaussian noise (Meng et al.'s causal tracing), --skip-gn to leave out: the clean prompt with noise added to the name's token
embeddings (hook_embed), standard deviation 3 x the standard deviation of the name tokens' embedding values (over the 600
names), 5 draws per person (torch.Generator seeded 7000 + c); restore the clean value of resid / attn / mlp (window 1 and 3)
at each (block, position) into the noised run; measure lc only (no partner town).
Writes per pair the raw log-probabilities (so any share can be computed later) and the page pair's grids."""
import argparse, json, os, random, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_grad_enabled(False); torch.set_num_threads(int(os.environ.get("L5_THREADS", "8")))
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))

ap = argparse.ArgumentParser(); ap.add_argument("ckpt"); ap.add_argument("out")
ap.add_argument("--device", default="cpu"); ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--pairs", default=None); ap.add_argument("--pair-seed", type=int, default=5000)
ap.add_argument("--skip-gn", action="store_true"); ap.add_argument("--only-pairs", action="store_true")
ap.add_argument("--gn-draws", type=int, default=5)
A = ap.parse_args()
DEV = A.device
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TPL = dict(F["templates"])["town"][0]
M = load(A.ckpt, DEV); NL = M.cfg.n_layers; t0 = time.time()
people = F["people"]; byid = {p["id"]: p for p in people}
PAGE_C, PAGE_R = 3, 15                          # Wade Vesrow (Wimden) and Madge Taffiss (Pluffden), as lesson 0


def enc(s): return T.encode(s).ids


def prompt(p):
    pre = TPL.split("{a}")[0].rstrip()           # "<name> lives in the town of"
    return [0] + enc(pre.format(p=p["name"])), enc(" " + p["town"])


RES = [f"blocks.0.hook_resid_pre"] + [f"blocks.{b}.hook_resid_post" for b in range(NL)]   # place 0: before block 1; b: after block b
ATT = [f"blocks.{b}.hook_attn_out" for b in range(NL)]
MLP = [f"blocks.{b}.hook_mlp_out" for b in range(NL)]
ALL = RES + ATT + MLP


def cache_of(ids, embed_noise=None):
    """every hook in ALL on one prompt: {name: [n, D]}"""
    hooks = []
    if embed_noise is not None:
        pos, z = embed_noise
        def add(x, hook): x[:, pos] = x[:, pos] + z; return x
        hooks.append(("hook_embed", add))
    out = {}
    def keep(x, hook): out[hook.name] = x[0].clone()
    hooks += [(n, keep) for n in ALL]
    M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=hooks)
    return out


def logp_rows(logits, n, ans):
    """sum over the answer's pieces of log P(piece), read at positions n-1 .. n+len(ans)-2, per row"""
    lp = logits.log_softmax(-1)
    return torch.stack([lp[:, n - 1 + j, a] for j, a in enumerate(ans)]).sum(0)


def run_patches(target, n, answers, patches, srcs, embed_noise=None, chunk=1024):
    """target: prompt ids (length n). answers: list of answer piece lists (teacher-forced after the prompt).
    patches: list of patches; a patch is a list of (hook name, positions, source key). srcs: {key: cache}.
    Returns tensor [len(patches), len(answers)] of log P(answer) in the patched run."""
    out = torch.empty(len(patches), len(answers))
    for ai, ans in enumerate(answers):
        ids = target + ans[:-1]
        for s in range(0, len(patches), chunk):
            P = patches[s:s + chunk]; B = len(P)
            per_hook = {}
            for i, pt in enumerate(P):
                for name, pos, key in pt:
                    for t in pos: per_hook.setdefault(name, []).append((i, t, key))
            hooks = []
            if embed_noise is not None:
                epos, z = embed_noise
                def add(x, hook): x[:, epos] = x[:, epos] + z; return x
                hooks.append(("hook_embed", add))
            for name, items in per_hook.items():
                rows = torch.tensor([i for i, _, _ in items], device=DEV); cols = torch.tensor([t for _, t, _ in items], device=DEV)
                vals = torch.stack([srcs[k][name][t] for _, t, k in items])
                def hk(x, hook, rows=rows, cols=cols, vals=vals): x[rows, cols] = vals; return x
                hooks.append((name, hk))
            toks = torch.tensor([ids] * B, device=DEV)
            lg = M.run_with_hooks(toks, fwd_hooks=hooks)
            out[s:s + B, ai] = logp_rows(lg, n, ans).float().cpu()
    return out


def base_logp(ids, n, answers, embed_noise=None):
    return run_patches(ids, n, answers, [[]], {}, embed_noise)[0]


# 1. who is answered right (greedy whole town, teacher-forced)
right = set()
for i in range(0, len(people), 100):
    chunk = people[i:i + 100]; pa = [prompt(p) for p in chunk]; seqs = [q + a for q, a in pa]
    L = max(map(len, seqs)); lg = M(torch.tensor([s + [0] * (L - len(s)) for s in seqs], device=DEV))
    for p, (q, a), l in zip(chunk, pa, lg):
        if all(int(l[len(q) - 1 + j].argmax()) == a[j] for j in range(len(a))): right.add(p["id"])
print("answered right:", len(right), "%.0fs" % (time.time() - t0), flush=True)

# 2. pairs
def ntok(p): return len(prompt(p)[0])
if A.pairs:
    pairs = json.load(open(A.pairs))["pairs"]
else:
    pairs = []
    for c in people:
        if c["id"] not in right: continue
        R = random.Random(A.pair_seed + c["id"])
        cand = [r for r in people if r["id"] in right and r["id"] != c["id"] and ntok(r) == ntok(c) and r["town"] != c["town"]]
        if c["id"] == PAGE_C and PAGE_R in [r["id"] for r in cand]:
            pairs.append(dict(c=c["id"], r=PAGE_R)); continue
        if cand: pairs.append(dict(c=c["id"], r=R.choice(cand)["id"]))
if A.limit: pairs = [p for p in pairs if p["c"] == PAGE_C] + [p for p in pairs if p["c"] != PAGE_C][:A.limit - 1]
print("pairs:", len(pairs), flush=True)
if A.only_pairs:
    json.dump(dict(ckpt=A.ckpt, right=sorted(right), pairs=pairs), open(A.out, "w")); sys.exit(0)

# embedding noise scale (Meng et al.: 3 x the standard deviation of the subject tokens' embeddings)
name_tok = sorted({t for p in people for t in enc(p["name"])})
emb_sd = float(M.embed.W_E[torch.tensor(name_tok, device=DEV)].std())
NU = 3 * emb_sd


def windows(b, w):
    return [x for x in range(b - w // 2, b + w // 2 + 1) if 0 <= x < NL]


res = []
for k, pr in enumerate(pairs):
    c, r = byid[pr["c"]], byid[pr["r"]]
    qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc); nm = len(enc(c["name"])); name_pos = list(range(1, 1 + nm))
    S = {"c": cache_of(qc), "r": cache_of(qr)}
    answers = [ac, ar]
    clean = base_logp(qc, n, answers); corr = base_logp(qr, n, answers)
    row = dict(c=c["id"], r=r["id"], rung=c["rung"], n=n, nm=nm, clean=clean.tolist(), corr=corr.tolist())
    for dname, src, tgt in (("denoise", "c", qr), ("noise", "r", qc)):
        # the target run's own cache (for holding later feed-forward outputs at their original values)
        tkey = "r" if src == "c" else "c"
        P = []
        P += [[(RES[b], [t], src)] for b in range(NL + 1) for t in range(n)]                 # resid grid
        P += [[(RES[b], name_pos, src)] for b in range(NL + 1)]                              # whole name
        for comp in (ATT, MLP):
            for w in (1, 3):
                P += [[(comp[x], [t], src) for x in windows(b, w)] for b in range(NL) for t in range(n)]
        # path: whole name after block 3 (RES[3]); later MLPs (blocks 4..6 = indices 3..5) held at the target's own values
        of = [n - 1]; everyone = list(range(n))
        for hold in (name_pos, of, everyone):
            P.append([(RES[3], name_pos, src)] + [(MLP[x], hold, tkey) for x in range(3, NL)])
        # path, the other way round: only the later feed-forward outputs at the name, from the source run
        P.append([(MLP[x], name_pos, src) for x in range(3, NL)])
        out = run_patches(tgt, n, answers, P, S)
        i = 0; g = {}
        def take(m):
            global i
            v = out[i:i + m]; i += m; return v
        g["resid"] = take((NL + 1) * n).reshape(NL + 1, n, 2)
        g["name"] = take(NL + 1)
        for cname in ("attn", "mlp"):
            for w in (1, 3): g[f"{cname}{w}"] = take(NL * n).reshape(NL, n, 2)
        g["path"] = take(4)
        assert i == len(P)
        row[dname] = {kk: [[round(x, 4) for x in y] for y in v.reshape(-1, 2).tolist()] if v.dim() > 1 else v for kk, v in g.items()}
    if not A.skip_gn:
        gen = torch.Generator().manual_seed(7000 + c["id"])
        draws = []
        for d in range(A.gn_draws):
            z = (torch.randn(nm, M.cfg.d_model, generator=gen) * NU).to(DEV)
            en = (name_pos, z)
            base = base_logp(qc, n, [ac], en)[0]
            P = [[(RES[b], [t], "c")] for b in range(NL + 1) for t in range(n)]
            for comp in (ATT, MLP):
                for w in (1, 3):
                    P += [[(comp[x], [t], "c") for x in windows(b, w)] for b in range(NL) for t in range(n)]
            out = run_patches(qc, n, [ac], P, S, embed_noise=en)[:, 0]
            draws.append(dict(base=float(base), out=out))
        base = sum(d["base"] for d in draws) / len(draws)
        # average the probability (Meng et al. average the restored probability over noise samples) and the log-probability
        pstack = torch.stack([d["out"].exp() for d in draws]).mean(0); lstack = torch.stack([d["out"] for d in draws]).mean(0)
        i = 0
        def tk(m):
            global i
            v = (pstack[i:i + m], lstack[i:i + m]); i += m; return v
        gn = dict(base_p=sum(torch.tensor(d["base"]).exp().item() for d in draws) / len(draws), base_lp=base,
                  base_each=[round(d["base"], 4) for d in draws])
        for kk, shape in (("resid", (NL + 1, n)), ("attn1", (NL, n)), ("attn3", (NL, n)), ("mlp1", (NL, n)), ("mlp3", (NL, n))):
            p_, l_ = tk(shape[0] * shape[1]); gn[kk + "_p"] = [[round(x, 6) for x in y] for y in p_.reshape(shape).tolist()]
            gn[kk + "_lp"] = [[round(x, 4) for x in y] for y in l_.reshape(shape).tolist()]
        row["gn"] = gn
    res.append(row)
    if k % 20 == 0: print(k, "/", len(pairs), "%.0fs" % (time.time() - t0), flush=True)

json.dump(dict(ckpt=A.ckpt, nu=NU, emb_sd=emb_sd, n_right=len(right), right=sorted(right), pairs=pairs,
               rung_right={str(rr): sum(1 for p in people if p["id"] in right and p["rung"] == rr) for rr in F["rungs"]},
               res=res, secs=round(time.time() - t0)), open(A.out, "w"))
print("wrote", A.out, "%.0fs" % (time.time() - t0))
