"""magpie_checks.py: lesson 1's measurements on magpie (3 seeds, final checkpoint) and untrained magpie (step 0 of each seed).

Task: indirect object (IO). "When Lily and Tom went to the store, Tom gave a lamp to" -> " Lily". The subject (S) is the
name said twice; the IO is the name said once. Prompts are built with the world's own templates and name lists
(src/world/magpie/gen_corpus.py: IOI_T, 13 training templates and 2 held out; story names, the last 8 never used in
indirect-object training), and only the everyday places (so every prompt of a template has the same token length).

Measured (the plan, written before the run, in ~/kb_data/interp/l1/PROGRESS.md):
 1 behaviour: logit difference LD = logit(IO) - logit(S) at the last token; accuracy = share with LD > 0; top-1 = share
   where IO is magpie's top token. Conditions: trained templates with trained names; held-out templates; held-out names;
   both held out. Orders ABBA and BABA. Control: untrained magpie.
 2 representation: a linear probe (multinomial logistic regression, numpy) for the identity of S, read from the stream at
   the last token after the embedding and after each block; train 2,000 prompts, test 1,000 other prompts.
   Controls: untrained magpie; shuffled labels (each prompt a random name: train and test accuracy).
 3 mechanism: mean-ablate each of the 36 heads (its output z replaced by its mean over prompts of the same template, at
   each position); LD drop. The candidate head of story (c): the head with the largest attention from the last token to
   the IO's position. Controls: 20 random heads (drawn from the other 35, fixed seed); all heads.
 4 plausibility: attention to IO against LD drop, one point a head; Spearman rank correlation.
 5 faithfulness: input-gradient saliency: gradient of LD with respect to the stream entering block 0, L2 norm a position,
   normalised to sum 1; share on the three name positions; trained against untrained, rank correlation of the maps.
Usage: python magpie_checks.py  (CPU, 8 threads; world venv). Writes out/magpie_checks.json."""
import glob, json, math, os, random, sys
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[_v] = "8"
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))
WM = os.path.join(H, "..", "..", "..", "src", "world", "magpie")
sys.path.insert(0, WM)
import model as MM
import gen_corpus as GC
from tokenizers import Tokenizer
torch.set_num_threads(8); torch.manual_seed(0)
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
T = Tokenizer.from_file(os.path.join(WM, "tokenizer.json"))
OUT = os.path.join(H, "out"); os.makedirs(OUT, exist_ok=True)
SEEDS = [0, 1, 2]
TEST = "--test" in sys.argv          # code check on random-initialised models, writes out/magpie_checks_TEST.json

def ckpt(seed, final):
    """the final checkpoint or step 0 of a seed; fails loudly if the world has not written it."""
    d = os.path.join(IT, "magpie", "runs", os.environ.get("MAGPIE_RUN", "magpie_s{}").format(seed))   # train.py: runs/<name>/ckpt_<step>.pt
    fs = sorted(glob.glob(os.path.join(d, "ckpt_*.pt")), key=lambda p: int(os.path.basename(p)[5:-3]))
    if not fs: raise SystemExit(f"no checkpoints in {d}")
    p = fs[-1] if final else os.path.join(d, "ckpt_0.pt")
    if not os.path.exists(p): raise SystemExit(f"missing {p}")
    return p

# ---- prompts ---------------------------------------------------------------
names = [n for n in GC.IOI_NAMES if len(T.encode(" " + n).ids) == 1 and len(T.encode(n).ids) == 1]
N_TRAIN, N_HELD = names[:-8], names[-8:]
PLACES = GC.IOI_PLACES
_info = [f for f in glob.glob(os.path.join(IT, "magpie", "data", "*.json")) if "ioi_names_held" in open(f).read(200000)]
if _info:
    _d = json.load(open(_info[0])); assert _d["ioi_names_held"] == N_HELD and _d["ioi_names_train"] == N_TRAIN, "name split differs from the corpus"
def tid(w): i = T.encode(" " + w).ids; assert len(i) == 1, w; return i[0]

def make(n, templates, pool, seed):
    R = random.Random(seed); out = []
    for _ in range(n):
        a, b = R.sample(pool, 2); t = R.choice(templates); order = R.choice(["ABBA", "BABA"])
        s = GC.build_ioi(GC.IOI_T[t], a, b, order, R.choice(PLACES), R.choice(GC.IOI_OBJ))
        ids = T.encode(s).ids
        # positions of the names: the IO once, S twice
        both = lambda w: {tid(w), T.encode(w).ids[0]}                       # with or without a leading space (sentence start)
        io_pos = [k for k, x in enumerate(ids) if x in both(a)]; s_pos = [k for k, x in enumerate(ids) if x in both(b)]
        assert len(io_pos) == 1 and len(s_pos) == 2, (s, io_pos, s_pos)
        out.append(dict(text=s, ids=ids, io=a, s=b, t=t, order=order, io_pos=io_pos[0], s1=s_pos[0], s2=s_pos[1]))
    return out

def batches(ps):
    """group prompts by token length (the same template and place give the same length)."""
    g = {}
    for i, p in enumerate(ps): g.setdefault((p["t"], len(p["ids"])), []).append(i)
    return list(g.values())

def run(m, ps, hooks=(), cache_names=None):
    """logit difference per prompt (and cached activations at the last token, if asked)."""
    ld = torch.zeros(len(ps)); cache = {}
    for idx in batches(ps):
        toks = torch.tensor([ps[i]["ids"] for i in idx])
        io = torch.tensor([tid(ps[i]["io"]) for i in idx]); s = torch.tensor([tid(ps[i]["s"]) for i in idx])
        with torch.no_grad():
            if cache_names:
                lg, c = m.run_with_cache(toks, names_filter=lambda n: n in cache_names)
                for k in cache_names:
                    cache.setdefault(k, torch.zeros(len(ps), c[k].shape[-1]))[idx] = c[k][:, -1].float()
            else:
                lg = m.run_with_hooks(toks, fwd_hooks=list(hooks(idx, toks) if callable(hooks) else hooks))
        last = lg[:, -1]
        ld[idx] = (last.gather(1, io[:, None]) - last.gather(1, s[:, None]))[:, 0]
        top = last.argmax(-1) == io
        for j, i in enumerate(idx): ps[i]["_top"] = bool(top[j])
    return ld, cache

def beh(m, ps):
    ld, _ = run(m, ps)
    return dict(acc=float((ld > 0).float().mean()), ld=float(ld.mean()), top1=float(np.mean([p["_top"] for p in ps])),
                acc_abba=float((ld[[i for i, p in enumerate(ps) if p["order"] == "ABBA"]] > 0).float().mean()),
                acc_baba=float((ld[[i for i, p in enumerate(ps) if p["order"] == "BABA"]] > 0).float().mean()))

def probe(X, y, ncls, Xte, yte, steps=400, lr=0.5, wd=1e-3):
    mu, sd = X.mean(0), X.std(0) + 1e-6; X = (X - mu) / sd; Xte = (Xte - mu) / sd
    Wt = np.zeros((X.shape[1], ncls)); b = np.zeros(ncls); Y = np.eye(ncls)[y]
    for _ in range(steps):
        z = X @ Wt + b; z -= z.max(1, keepdims=True); p = np.exp(z); p /= p.sum(1, keepdims=True)
        Wt -= lr * (X.T @ (p - Y) / len(X) + wd * Wt); b -= lr * (p - Y).mean(0)
    acc = lambda A, t: float(((A @ Wt + b).argmax(1) == t).mean())
    return acc(X, y), acc(Xte, yte)

def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float); rb = np.argsort(np.argsort(b)).astype(float)
    ra -= ra.mean(); rb -= rb.mean(); return float((ra * rb).sum() / math.sqrt((ra ** 2).sum() * (rb ** 2).sum()))

def stream_at_last(m, ps):
    names_ = [f"blocks.{l}.hook_resid_post" for l in range(6)] + ["blocks.0.hook_resid_pre"]
    _, c = run(m, ps, cache_names=names_)
    return [c["blocks.0.hook_resid_pre"].numpy()] + [c[f"blocks.{l}.hook_resid_post"].numpy() for l in range(6)]

def head_stats(m, ps):
    """per head: mean attention from the last token to IO and to S2; LD drop when mean-ablated."""
    nl, nh = m.cfg.n_layers, m.cfg.n_heads
    att_io = np.zeros((nl, nh)); att_s = np.zeros((nl, nh)); zmean = {}
    for idx in batches(ps):
        toks = torch.tensor([ps[i]["ids"] for i in idx])
        with torch.no_grad():
            _, c = m.run_with_cache(toks, names_filter=lambda n: n.endswith("hook_pattern") or n.endswith("hook_z"))
        for l in range(nl):
            pat = c[f"blocks.{l}.attn.hook_pattern"][:, :, -1]          # [B, H, k]
            for j, i in enumerate(idx):
                att_io[l] += pat[j, :, ps[i]["io_pos"]].cpu().numpy(); att_s[l] += pat[j, :, ps[i]["s2"]].cpu().numpy()
            zmean[(tuple(idx), l)] = c[f"blocks.{l}.attn.hook_z"].mean(0, keepdim=True)
    att_io /= len(ps); att_s /= len(ps)
    base, _ = run(m, ps)
    drop = np.zeros((nl, nh))
    for l in range(nl):
        for h in range(nh):
            def hooks(idx, toks, l=l, h=h):
                zm = zmean[(tuple(idx), l)]
                def f(z, hook): z[:, :, h] = zm[:, :, h]; return z
                return [(f"blocks.{l}.attn.hook_z", f)]
            ld, _ = run(m, ps, hooks=hooks)
            drop[l, h] = float((base - ld).mean())
    return att_io, att_s, drop, float(base.mean())

def saliency(m, ps):
    out = []
    for idx in batches(ps):
        toks = torch.tensor([ps[i]["ids"] for i in idx])
        io = torch.tensor([tid(ps[i]["io"]) for i in idx]); s = torch.tensor([tid(ps[i]["s"]) for i in idx])
        x0 = (m.embed.W_E[toks] + m.pos_embed.W_pos[: toks.shape[1]][None]).detach().clone().requires_grad_(True)
        with torch.enable_grad():
            lg = m.run_with_hooks(toks, fwd_hooks=[("blocks.0.hook_resid_pre", lambda x, hook: x0)])
            last = lg[:, -1]; ((last.gather(1, io[:, None]) - last.gather(1, s[:, None])).sum()).backward()
        g = x0.grad.norm(dim=-1); g = g / g.sum(-1, keepdim=True)
        for j, i in enumerate(idx): out.append((i, g[j].numpy()))
    return [g for _, g in sorted(out, key=lambda t: t[0])]

def main():
    P = {}
    sets = dict(trained=make(1000, GC.IOI_TRAIN_T, N_TRAIN, 1), held_templates=make(1000, GC.IOI_HELD_T, N_TRAIN, 2),
                held_names=make(1000, GC.IOI_TRAIN_T, N_HELD, 3), held_both=make(1000, GC.IOI_HELD_T, N_HELD, 4))
    probe_tr, probe_te = make(2000, GC.IOI_TRAIN_T, N_TRAIN, 5), make(1000, GC.IOI_TRAIN_T, N_TRAIN, 6)
    heads_set = make(600, GC.IOI_TRAIN_T, N_TRAIN, 7)
    sal_set = make(300, GC.IOI_TRAIN_T, N_TRAIN, 8)
    K = len(N_TRAIN); cls = {n: i for i, n in enumerate(N_TRAIN)}
    P["meta"] = dict(names_train=N_TRAIN, names_held=N_HELD, templates=GC.IOI_T, held_templates=GC.IOI_HELD_T, places=PLACES,
                     example=sets["trained"][0]["text"], n=dict(behaviour=1000, probe_train=2000, probe_test=1000, heads=600, saliency=300),
                     probe_classes=K)
    for seed in SEEDS:
        for final in (True, False):
            key = f"seed{seed}_" + ("trained" if final else "untrained")
            if TEST: torch.manual_seed(seed); m = MM.Magpie().eval(); path = "TEST-random-init"
            else: path = ckpt(seed, final); m = MM.load(path)
            r = dict(checkpoint=os.path.basename(path))
            r["behaviour"] = {k: beh(m, v) for k, v in sets.items()}
            # probes
            Xtr, Xte = stream_at_last(m, probe_tr), stream_at_last(m, probe_te)
            ytr = np.array([cls[p["s"]] for p in probe_tr]); yte = np.array([cls[p["s"]] for p in probe_te])
            rs = np.random.default_rng(seed); ytr_sh, yte_sh = rs.integers(0, K, len(ytr)), rs.integers(0, K, len(yte))
            r["probe"] = [dict(site=s_, **dict(zip(("train", "test"), probe(a, ytr, K, b, yte))),
                               **dict(zip(("shuf_train", "shuf_test"), probe(a, ytr_sh, K, b, yte_sh))))
                          for s_, a, b in zip(["embed"] + [f"block {l}" for l in range(6)], Xtr, Xte)]
            # heads
            att_io, att_s, drop, base = head_stats(m, heads_set)
            l, h = np.unravel_index(att_io.argmax(), att_io.shape)
            others = [(a, b) for a in range(6) for b in range(6) if (a, b) != (l, h)]
            rnd = random.Random(100 + seed).sample(others, 20)
            r["heads"] = dict(base_ld=base, att_io=att_io.round(4).tolist(), att_s=att_s.round(4).tolist(), drop=drop.round(4).tolist(),
                              candidate=f"{l}.{h}", candidate_att=float(att_io[l, h]), candidate_drop=float(drop[l, h]),
                              random_heads=[f"{a}.{b}" for a, b in rnd], random_drops=[float(drop[a, b]) for a, b in rnd],
                              rank_of_candidate_by_drop=int((drop > drop[l, h]).sum()) + 1,
                              top_by_drop=[f"{a}.{b}" for a, b in zip(*np.unravel_index(np.argsort(-drop, axis=None)[:5], drop.shape))],
                              spearman_att_drop=spearman(att_io.ravel(), drop.ravel()))
            r["_sal"] = saliency(m, sal_set)
            P[key] = r; print(key, json.dumps({k: v for k, v in r.items() if k in ("behaviour",)})[:400], r["heads"]["candidate"], r["heads"]["candidate_drop"], flush=True)
    # saliency: trained against untrained, per seed
    for seed in SEEDS:
        a, b = P[f"seed{seed}_trained"].pop("_sal"), P[f"seed{seed}_untrained"].pop("_sal")
        def share(gs, key): return float(np.mean([g[[p["io_pos"], p["s1"], p["s2"]]].sum() for g, p in zip(gs, sal_set)]))
        P[f"seed{seed}_saliency"] = dict(share_names_trained=share(a, 0), share_names_untrained=share(b, 0),
                                         share_uniform=float(np.mean([3 / len(p["ids"]) for p in sal_set])),
                                         share_io_trained=float(np.mean([g[p["io_pos"]] for g, p in zip(a, sal_set)])),
                                         share_io_untrained=float(np.mean([g[p["io_pos"]] for g, p in zip(b, sal_set)])),
                                         rank_corr=float(np.mean([spearman(x, y) for x, y in zip(a, b)])),
                                         example_tokens=[T.id_to_token(i).replace("Ġ", " ") for i in sal_set[0]["ids"]],
                                         example_trained=[round(float(v), 4) for v in a[0]], example_untrained=[round(float(v), 4) for v in b[0]],
                                         example_text=sal_set[0]["text"])
    json.dump(P, open(os.path.join(OUT, "magpie_checks_TEST.json" if TEST else "magpie_checks.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
