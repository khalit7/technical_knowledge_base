"""l6_atp.py: lesson 6's main run on magpie (one seed, one checkpoint per call): exact activation patching of every
component at every prompt position against attribution patching (AtP), its diagnostics and AtP*'s two fixes. 32-bit.

Usage: $IT_WORLD/venv/bin/python l6_atp.py <checkpoint.pt> <lesson-5 raw map s<k>.json (for its pairs)> <out.pt>
                                          [--device cuda] [--limit N]

Pairs: lesson 5's (symmetric token replacement: every person c the seed answers right, a partner r with the same number of
tokens and another town; Wade Vesrow (id 3) with Madge Taffiss (id 15)), read from lesson 5's raw output, so the exact
answer is computed on the same prompts. Prompt "<name> lives in the town of" after <|endoftext|>.
Metric pieces, whole towns teacher-forced: lc = log P(c's town), lr = log P(r's town); LD = lc - lr (lesson 5).

Components ("nodes"), each at every prompt position t (TransformerLens names; blocks counted from 0 in code):
  z     each head's output before W_O, blocks.l.attn.hook_z[:, t, h]       [L, n, H]
  q,k,v each head's query, key, value, blocks.l.attn.hook_q/k/v[:, t, h]   [L, n, H]
  mlp   each block's feed-forward output, blocks.l.hook_mlp_out[:, t]       [L, n]
  resid the stream before block 1 and after each block                     [L+1, n]
Directions: denoise (source = clean run c, target = corrupted run r) and noise (source r, target c).
Exact: put the source value of ONE node into the target run, recompute the rest, read lc and lr.
  Also, for z, v and mlp nodes, the same patch with every attention pattern held at the target run's values ("fp"),
  with every LayerNorm scale held ("fl"), and both ("fb"); held values come from the target run itself.
AtP estimate of a node: (a_source - a_target) . d(lc)/da and . d(lr)/da at the target run (one backward pass each for the
  two answer sequences). Gradient variants matching the exact ones: pattern detached (fp), LN scale detached (fl), both (fb).
AtP* QK fix (Kramar et al. 2024, eqs. 6 to 10): for q and k nodes, the attention pattern is recomputed exactly with the
  source query (or key) and the change in the pattern is multiplied by d(metric)/d(pattern).
GradDrop (same paper, eq. 11): for each block l, the AtP estimate with the gradient through block l's attention and MLP
  outputs (all positions) set to 0; kept per block, signed, for lc and lr (aggregate later: mean of |LD estimate| x L/(L-1)).
Writes a torch file: per pair a dict of float tensors (last dim 2 = lc, lr)."""
import argparse, json, math, os, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"); sys.path.insert(0, WORLD)
from model import load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_num_threads(int(os.environ.get("L6_THREADS", "8")))
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))

ap = argparse.ArgumentParser(); ap.add_argument("ckpt"); ap.add_argument("l5raw"); ap.add_argument("out")
ap.add_argument("--device", default="cpu"); ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--chunk", type=int, default=2048); ap.add_argument("--qk-only", action="store_true"); ap.add_argument("--max-minutes", type=float, default=22)
A = ap.parse_args(); DEV = A.device
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TPL = dict(F["templates"])["town"][0]
M = load(A.ckpt, DEV); M.requires_grad_(False)
L, H = M.cfg.n_layers, M.cfg.n_heads
byid = {p["id"]: p for p in F["people"]}
pairs = json.load(open(A.l5raw))["pairs"]
if A.limit: pairs = [p for p in pairs if p["c"] == 3] + [p for p in pairs if p["c"] != 3][:A.limit - 1]
t0 = time.time()


def enc(s): return T.encode(s).ids


def prompt(p):
    pre = TPL.split("{a}")[0].rstrip()
    return [0] + enc(pre.format(p=p["name"])), enc(" " + p["town"])


HOOK = {"z": [f"blocks.{l}.attn.hook_z" for l in range(L)], "q": [f"blocks.{l}.attn.hook_q" for l in range(L)],
        "k": [f"blocks.{l}.attn.hook_k" for l in range(L)], "v": [f"blocks.{l}.attn.hook_v" for l in range(L)],
        "mlp": [f"blocks.{l}.hook_mlp_out" for l in range(L)],
        "resid": ["blocks.0.hook_resid_pre"] + [f"blocks.{l}.hook_resid_post" for l in range(L)]}
HEADED = {"z", "q", "k", "v"}
PAT = [f"blocks.{l}.attn.hook_pattern" for l in range(L)]
SCALE = [f"blocks.{l}.ln1.hook_scale" for l in range(L)] + [f"blocks.{l}.ln2.hook_scale" for l in range(L)] + ["ln_final.hook_scale"]
ALLH = [h for g in HOOK.values() for h in g]


def nodes(g, n):
    """node list of group g: (hook, t, head or None), in the order of the result tensor's flattening"""
    if g in HEADED: return [(HOOK[g][l], t, h) for l in range(L) for t in range(n) for h in range(H)]
    return [(HOOK[g][l], t, None) for l in range(len(HOOK[g])) for t in range(n)]


def shape(g, n): return (L, n, H) if g in HEADED else (len(HOOK[g]), n)


def cache_run(ids):
    """forward on one sequence keeping every node hook, patterns and LN scales: {name: [T, ...]} (no grad)"""
    out = {}
    def keep(x, hook): out[hook.name] = x[0].detach().clone()
    with torch.no_grad():
        M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(h, keep) for h in ALLH + PAT + SCALE])
    return out


def logp_of(logits, n, ans):
    lp = logits.log_softmax(-1)
    return torch.stack([lp[:, n - 1 + j, a] for j, a in enumerate(ans)]).sum(0)


class ZeroGrad(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x): return x.view_as(x)
    @staticmethod
    def backward(ctx, g): return torch.zeros_like(g)


def grads(ids, n, ans, variant="", drop=None):
    """gradient of log P(ans) (teacher-forced) w.r.t. every node hook (prompt positions) and every attention pattern.
    variant: 'p' in it detaches patterns, 'l' detaches LN scales. drop: block index whose attn and mlp outputs get zero grad."""
    acts = {}
    def keep(x, hook):
        x = x if x.requires_grad else x.requires_grad_(True)
        acts[hook.name] = x; return x
    hooks = []
    # leaf-like capture: make each hooked activation a node we can take grads of
    def cap(x, hook):
        y = x.clone(); y.retain_grad(); acts[hook.name] = y; return y
    hooks += [(h, cap) for h in ALLH]
    if "p" in variant: hooks += [(h, lambda x, hook: x.detach()) for h in PAT]
    else: hooks += [(h, cap) for h in PAT]
    if "l" in variant: hooks += [(h, lambda x, hook: x.detach()) for h in SCALE]
    if drop is not None:
        hooks += [(f"blocks.{drop}.hook_attn_out", lambda x, hook: ZeroGrad.apply(x)), (f"blocks.{drop}.hook_mlp_out", lambda x, hook: ZeroGrad.apply(x))]
    emb = M.embed.W_E[torch.tensor([ids], device=DEV)]
    with torch.enable_grad():
        # start the graph at the embedding so every later activation needs grad
        def e(x, hook): return emb.clone().requires_grad_(True)
        lg = M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[("hook_embed", e)] + hooks)
        lp = logp_of(lg, n, ans)[0]
        lp.backward()
    g = {}
    for h, a in acts.items():
        gg = a.grad
        g[h] = torch.zeros_like(a[0, :n]) if gg is None else gg[0, :n].detach()
    return float(lp.detach()), g


def atp(src, tgt, gr, g, n):
    """AtP estimate per node of group g: (src - tgt) . grad, summed over the node's dims -> tensor shape(g, n)"""
    out = []
    for hname in HOOK[g]:
        d = (src[hname][:n] - tgt[hname][:n]) * gr[hname]
        out.append(d.sum(-1))                       # [n, H] or [n]
    return torch.stack(out).cpu()


def qk_fix(src, tgt, gr, n):
    """AtP* QK fix for q and k nodes: exact change of the attention pattern times d(metric)/d(pattern). Also returns the
    largest absolute change of any attention weight caused by the node (Kramar et al.'s Figure 4 colouring).
    Every query row of the target sequence counts (eq. 10 sums over all queries), including the appended answer pieces,
    which attend to the prompt's keys. (Fixed 2027-01-02: the first version kept only the prompt's query rows.)"""
    dh = M.cfg.d_head
    eq = torch.zeros(L, n, H); ek = torch.zeros(L, n, H); mq = torch.zeros(L, n, H); mk = torch.zeros(L, n, H)
    N = tgt[PAT[0]].shape[-1]                                           # target sequence length (prompt + answer pieces)
    mask = torch.ones(N, N, dtype=torch.bool, device=DEV).tril()
    for l in range(L):
        qT, kT = tgt[HOOK["q"][l]][:N], tgt[HOOK["k"][l]][:N]          # [N, H, dh]
        qS, kS = src[HOOK["q"][l]][:n], src[HOOK["k"][l]][:n]          # source: prompt positions only
        P0 = tgt[PAT[l]][:, :N, :N]                                     # [H, N, N]
        gP = gr[PAT[l]][:, :N, :N] if PAT[l] in gr else torch.zeros_like(P0)
        sc = torch.einsum("qhe,khe->hqk", qT, kT) / math.sqrt(dh)
        # queries: row t (< n) uses the source query; only that row changes
        scq = sc.clone(); scq[:, :n, :] = torch.einsum("qhe,khe->hqk", qS, kT) / math.sqrt(dh)
        Pq = scq.masked_fill(~mask, float("-inf")).softmax(-1)
        dq = (Pq - P0)[:, :n, :]
        eq[l] = (dq * gP[:, :n, :]).sum(-1).T.cpu(); mq[l] = dq.abs().amax(-1).T.cpu()
        # keys: key s (< n) replaced; every query row t >= s changes, answer rows included
        for s in range(n):
            sck = sc.clone()
            sck[:, :, s] = torch.einsum("qhe,he->hq", qT, kS[s]) / math.sqrt(dh)
            Pk = sck.masked_fill(~mask, float("-inf")).softmax(-1)
            dk = Pk - P0
            ek[l, s] = (dk * gP).sum((-1, -2)).cpu(); mk[l, s] = dk.abs().amax((-1, -2)).cpu()
    return eq, ek, mq, mk


def run_patches(tgt_ids, n, ans, items, src, tgtc, freeze):
    """items: list of (hook, t, head). One row per item. freeze: '' or contains 'p' / 'l' (held at tgtc's values).
    Returns log P(ans) per row."""
    out = torch.empty(len(items))
    for s0 in range(0, len(items), A.chunk):
        P = items[s0:s0 + A.chunk]; B = len(P)
        per = {}
        for i, (h, t, hd) in enumerate(P): per.setdefault(h, []).append((i, t, hd))
        hooks = []
        for h, its in per.items():
            rows = torch.tensor([i for i, _, _ in its], device=DEV); cols = torch.tensor([t for _, t, _ in its], device=DEV)
            if its[0][2] is None:
                vals = torch.stack([src[h][t] for _, t, _ in its])
                def hk(x, hook, rows=rows, cols=cols, vals=vals): x[rows, cols] = vals; return x
            else:
                hds = torch.tensor([hd for _, _, hd in its], device=DEV)
                vals = torch.stack([src[h][t, hd] for _, t, hd in its])
                def hk(x, hook, rows=rows, cols=cols, hds=hds, vals=vals): x[rows, cols, hds] = vals; return x
            hooks.append((h, hk))
        if "p" in freeze: hooks += [(h, lambda x, hook: tgtc[hook.name][None].expand_as(x).clone()) for h in PAT]
        if "l" in freeze: hooks += [(h, lambda x, hook: tgtc[hook.name][None].expand_as(x).clone()) for h in SCALE]
        with torch.no_grad():
            lg = M.run_with_hooks(torch.tensor([tgt_ids] * B, device=DEV), fwd_hooks=hooks)
            out[s0:s0 + B] = logp_of(lg, n, ans).float().cpu()
    return out


if A.qk_only:
    # rerun only the QK fix for the pairs of an existing out file; writes <out minus .pt>_qk.pt: per pair qkfix_q, qkfix_k
    old = torch.load(A.out)["res"]; qo = A.out[:-3] + "_qk.pt"; QK = torch.load(qo)["res"] if os.path.exists(qo) else []
    doneq = {x["c"] for x in QK}
    for k, row0 in enumerate(old):
        if row0["c"] in doneq: continue
        if time.time() - t0 > A.max_minutes * 60: print("time limit", len(QK), flush=True); break
        c, r = byid[row0["c"]], byid[row0["r"]]; qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc)
        srcc = {"c": cache_run(qc), "r": cache_run(qr)}; row = dict(c=c["id"])
        for dname, s_, tq in (("denoise", "c", qr), ("noise", "r", qc)):
            Q, K = [], []
            for ai, ans in enumerate((ac, ar)):
                ids = tq + ans[:-1]; tgtc = cache_run(ids); g = grads(ids, n, ans, "")[1]
                eq, ek, _, _ = qk_fix(srcc[s_], tgtc, g, n); Q.append(eq); K.append(ek)
            row[dname] = dict(qkfix_q=torch.stack(Q, -1), qkfix_k=torch.stack(K, -1))
        QK.append(row)
        if k % 50 == 0: print(k, "/", len(old), "%.0fs" % (time.time() - t0), flush=True); torch.save(dict(res=QK, complete=False), qo)
    torch.save(dict(res=QK, complete=len(QK) == len(old)), qo); print("wrote", qo, len(QK)); sys.exit(0)

res = []
if os.path.exists(A.out):                           # resume: keep the pairs already done
    old = torch.load(A.out); res = old["res"]; print("resuming after", len(res), "pairs", flush=True)
done = {x["c"] for x in res}
for k, pr in enumerate(pairs):
    if pr["c"] in done: continue
    if time.time() - t0 > A.max_minutes * 60:
        print("time limit; stopping at", len(res), flush=True); break
    c, r = byid[pr["c"]], byid[pr["r"]]
    qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc); nm = len(enc(c["name"]))
    assert len(qr) == n
    row = dict(c=c["id"], r=r["id"], rung=c["rung"], n=n, nm=nm)
    srcc = {"c": cache_run(qc), "r": cache_run(qr)}
    for dname, s, tq in (("denoise", "c", qr), ("noise", "r", qc)):
        src = srcc[s]; D = {}
        base = []; G = {}
        for ai, ans in enumerate((ac, ar)):
            ids = tq + ans[:-1]
            tgtc = cache_run(ids)
            for var in ("", "p", "l", "pl"):
                lp, g = grads(ids, n, ans, var)
                if var == "": base.append(lp)
                G[(ai, var)] = g
            for dl in range(L):
                G[(ai, f"d{dl}")] = grads(ids, n, ans, "", drop=dl)[1]
            # exact patches
            for g_ in ("z", "q", "k", "v", "mlp", "resid"):
                D.setdefault(f"exact_{g_}", []).append(run_patches(ids, n, ans, nodes(g_, n), src, tgtc, "").reshape(shape(g_, n)))
            for fr in ("p", "l", "pl"):
                for g_ in ("z", "v", "mlp"):
                    if fr == "l" and g_ == "v": continue
                    D.setdefault(f"exact{fr}_{g_}", []).append(run_patches(ids, n, ans, nodes(g_, n), src, tgtc, fr).reshape(shape(g_, n)))
            tgtP = tgtc                                   # target cache (the prompt positions are the same in both sequences)
            for var in ("", "p", "l", "pl"):
                for g_ in ("z", "q", "k", "v", "mlp", "resid"):
                    D.setdefault(f"atp{var}_{g_}", []).append(atp(src, tgtP, G[(ai, var)], g_, n))
            for dl in range(L):
                for g_ in ("z", "mlp"):
                    D.setdefault(f"gd{dl}_{g_}", []).append(atp(src, tgtP, G[(ai, f"d{dl}")], g_, n))
            eq, ek, mq, mk = qk_fix(src, tgtP, G[(ai, "")], n)
            D.setdefault("qkfix_q", []).append(eq); D.setdefault("qkfix_k", []).append(ek)
            if ai == 0: D["maxdattn_q"] = mq; D["maxdattn_k"] = mk
        row[dname] = {kk: (torch.stack(v, -1) if isinstance(v, list) else v) for kk, v in D.items()}
        row[dname]["base"] = torch.tensor(base)
    # clean and corrupted baselines for the share: target of denoise = corrupted run, of noise = clean run
    row["corr"] = row["denoise"]["base"]; row["clean"] = row["noise"]["base"]
    res.append(row)
    if k % 20 == 0: print(k, "/", len(pairs), "%.0fs" % (time.time() - t0), flush=True)
    if len(res) % 50 == 0: torch.save(dict(ckpt=A.ckpt, pairs=pairs, res=res, complete=False), A.out)

torch.save(dict(ckpt=A.ckpt, pairs=pairs, res=res, complete=len(res) == len(pairs), secs=round(time.time() - t0)), A.out)
print("wrote", A.out, "%.0fs" % (time.time() - t0))
