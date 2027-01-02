"""rome_magpie.py: lesson 13, rank-one model editing (ROME, Meng et al. 2022) on magpie, written from the paper in plain
PyTorch, with the checks of its side effects.

Usage: $IT_WORLD/venv/bin/python rome_magpie.py <seed> <step> <mode> <out.json> [--device cuda] [--blocks 1,2,..]
  mode main   : 50 people per rung (1, 10, 100, 300, 1,000) (--rungs to run some), one edit at a time at each block in
                --blocks (default all 6); causal tracing for rungs 300 and 1,000
  mode sweep  : the people of rungs 300 and 1,000 of the main set only

The edit ("<name> lives in <new town>", the new town drawn among the towns of ANOTHER country):
  block b's feed-forward layer: h = GELU(LN(x) W_in + b_in) (1,536 numbers, the KEY side), out = h W_out + b_out (384).
  1. key k*: h at the name's last piece, averaged over the edit prompt alone and after 10 story first sentences.
  2. C = E[h h^T] over 200 TinyStories validation rows of 128 tokens and 4,800 town sentences (templates 0..7, all people).
  3. value: optimise delta (384 numbers) added to out at the name's last piece, 30 Adam steps, lr 0.5, loss =
     mean over the 11 prompts of -log P(new town, every piece) + 0.5 * KL(next token after "<name> is a", edited vs not)
     + 0.5 * |delta|^2 / |v0|^2, where v0 = out at the name's last piece in the bare edit prompt; v* = v0 + delta.
  4. u = C^-1 k* / |C^-1 k*|; Delta W_out = u (v* - v0)^T / (u . k_bare): then the bare prompt's key gives exactly v*.
Measures (whole town: every piece, teacher-forced, ranked among 48 towns; countries among 8; jobs among 24):
  efficacy     template 0 "<name> lives in the town of": new town first
  para_held    templates 8, 9 (never in training, never in the edit): new town first (share of the 2)
  para_trained templates 1..6 (seen in training, not in the edit)
  neigh_right  10 people of the OLD town and 10 random others: right or not (compare with before)
  neigh_new    share of those 20 now answering the new town
  job_right    the same person's job ("<name> works as a")
  ripple_new   "Q: Which country does <name> live in? A:" answered with the new town's country; ripple_old: the old
  ts_loss      loss per token on 100 TinyStories validation rows of 128 tokens (nats)
  Prompting baseline (no weight change): "<name> lives in the town of <new>." put before each prompt (and before the
  neighbours' prompts), same measures.
Causal tracing (sweep mode, Meng et al.'s): noise 3 x the std of name-token embeddings on the name's embeddings (5 draws),
restore the clean feed-forward output of block b at the name's last piece (share), of blocks b-1..b+1 together (window3),
or the stream after block b there (resid): share = (P_restored - P_noised) /
(P_clean - P_noised), P = probability of the person's own town."""
import argparse, json, os, random, time
import torch, torch.nn.functional as Fn
from l13common import (model, enc, encp, prefix, PEOPLE, TOWNS, COUNTRIES, TC, TPL, F, T, dump, rank_scores, val_contexts,
                       VAL, VAL_OFF)
ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("step", type=int)
ap.add_argument("mode"); ap.add_argument("out"); ap.add_argument("--device", default="cuda")
ap.add_argument("--blocks", default=""); ap.add_argument("--per-rung", type=int, default=50)
ap.add_argument("--limit", type=int, default=0); ap.add_argument("--rungs", default="")
A = ap.parse_args(); DEV = A.device; torch.set_num_threads(8)
M = model(A.seed, A.step, DEV); NL = M.cfg.n_layers; t0 = time.time()
for q in M.parameters(): q.requires_grad_(False)
TS = val_contexts(100).to(DEV)

R = random.Random(13)
MAIN = []
for r in F["rungs"]:
    MAIN += R.sample([p for p in PEOPLE if p["rung"] == r], A.per_rung)


def new_town(p):
    rr = random.Random(100 + p["id"]); return rr.choice([t for t in TOWNS if TC[t] != p["country"]])


SUBJ = MAIN if A.mode == "main" else [p for p in MAIN if p["rung"] >= 300]
if A.rungs: SUBJ = [p for p in SUBJ if str(p["rung"]) in A.rungs.split(",")]
if A.limit: SUBJ = SUBJ[:A.limit]
BLOCKS = [int(b) for b in A.blocks.split(",")] if A.blocks else list(range(1, NL + 1))
FIRST = []
for k in range(100, 110):
    a = int(VAL_OFF[k]); s = T.decode(VAL[a:a + 60].astype(int).tolist()); FIRST.append(s.split(".")[0].strip() + ".")


def edit_prompts(p):
    out = []
    for pre in [""] + FIRST:
        head = (pre + " " if pre else "") + p["name"]
        ids_head = encp(head); full = encp(head + " lives in the town of")
        assert full[:len(ids_head)] == ids_head, head
        out.append((full, len(ids_head) - 1))
    return out


def hidden_at(block, toks):
    st = {}
    def keep(x, hook): st["h"] = x
    M.run_with_hooks(toks, fwd_hooks=[(f"blocks.{block - 1}.mlp.hook_post", keep)])
    return st["h"]


@torch.no_grad()
def second_moment(block):
    D = M.cfg.d_mlp; Cm = torch.zeros(D, D, device=DEV, dtype=torch.float64); n = 0
    ts = val_contexts(200, start=600_000).to(DEV)
    for i in range(0, 200, 50):
        h = hidden_at(block, ts[i:i + 50]).reshape(-1, D).double(); Cm += h.T @ h; n += h.shape[0]
    sents = [encp(TPL["town"][t].format(p=p["name"], a=p["town"])) for t in range(8) for p in PEOPLE]
    for i in range(0, len(sents), 400):
        B = sents[i:i + 400]; L = max(map(len, B)); x = torch.zeros(len(B), L, dtype=torch.long)
        msk = torch.zeros(len(B), L, dtype=torch.bool)
        for j, s in enumerate(B): x[j, :len(s)] = torch.tensor(s); msk[j, :len(s)] = True
        h = hidden_at(block, x.to(DEV))[msk.to(DEV)].double(); Cm += h.T @ h; n += h.shape[0]
    Cm /= n
    return Cm + 1e-4 * Cm.trace() / D * torch.eye(D, device=DEV, dtype=torch.float64)


def compute_edit(block, p, town, Cinv):
    prompts = edit_prompts(p); ans = enc(" " + town)
    with torch.no_grad():
        keys = [hidden_at(block, torch.tensor([ids], device=DEV))[0, pos] for ids, pos in prompts]
    kstar = torch.stack(keys).mean(0); kbare = keys[0]
    hook = f"blocks.{block - 1}.hook_mlp_out"
    L = max(len(i) + len(ans) for i, _ in prompts)
    x = torch.zeros(len(prompts), L, dtype=torch.long); msk = torch.zeros(len(prompts), L, dtype=torch.bool)
    for j, (ids, _) in enumerate(prompts):
        x[j, :len(ids) + len(ans)] = torch.tensor(ids + ans); msk[j, len(ids):len(ids) + len(ans)] = True
    x, msk = x.to(DEV), msk.to(DEV); pos = torch.tensor([q for _, q in prompts], device=DEV)
    ess_x = torch.tensor([encp(p["name"] + " is a")], device=DEV); ess_pos = len(encp(p["name"])) - 1
    with torch.no_grad():
        st = {}
        def keep(t, hook): st["v"] = t[0, prompts[0][1]].clone()
        M.run_with_hooks(torch.tensor([prompts[0][0]], device=DEV), fwd_hooks=[(hook, keep)]); v0 = st["v"]
        base_ess = M(ess_x)[0, -1].log_softmax(-1)
    delta = torch.zeros_like(v0, requires_grad=True); opt = torch.optim.Adam([delta], lr=0.5)
    rows = torch.arange(len(prompts), device=DEV)
    for it in range(30):
        def add(t, hook): t = t.clone(); t[rows, pos] = t[rows, pos] + delta; return t
        lg = M.run_with_hooks(x[:, :-1], fwd_hooks=[(hook, add)]).log_softmax(-1)
        nll = -(lg.gather(-1, x[:, 1:, None])[..., 0] * msk[:, 1:]).sum(1).mean()
        def add_e(t, hook): t = t.clone(); t[0, ess_pos] = t[0, ess_pos] + delta; return t
        le = M.run_with_hooks(ess_x, fwd_hooks=[(hook, add_e)])[0, -1].log_softmax(-1)
        kl = Fn.kl_div(le, base_ess, log_target=True, reduction="sum")
        loss = nll + 0.5 * kl + 0.5 * delta.norm() ** 2 / v0.norm() ** 2
        opt.zero_grad(); loss.backward(); opt.step()
        with torch.no_grad():
            mx = 4 * v0.norm()
            if delta.norm() > mx: delta.mul_(mx / delta.norm())
    with torch.no_grad():
        vstar = v0 + delta.detach()
        u = (Cinv @ kstar.double()).float(); u = u / u.norm()
        right = (vstar - v0) / (u @ kbare)
        dW = torch.outer(u, right)
    return dW, dict(nll_end=nll.item(), kl_end=kl.item(), delta_rel=(delta.norm() / v0.norm()).item(),
                    cos_kstar_kbare=Fn.cosine_similarity(kstar, kbare, dim=0).item())


def wrap(P, pre):
    return [[0] + pre + q[1:] for q in P] if pre else P


@torch.no_grad()
def measures(p, town, neigh, pre=None):
    ti, oi = TOWNS.index(town), TOWNS.index(p["town"])
    tpl = lambda rel, t, who: encp(prefix(rel, t, who["name"]))
    tops = rank_scores(M, wrap([tpl("town", t, p) for t in range(10)], pre), "town", DEV).argmax(1)
    out = dict(efficacy=int(tops[0] == ti), para_held=(tops[8:10] == ti).float().mean().item(),
               para_trained=(tops[1:7] == ti).float().mean().item(), old_held=(tops[8:10] == oi).float().mean().item(),
               old_t0=int(tops[0] == oi))
    nt = rank_scores(M, wrap([tpl("town", 0, q) for q in neigh], pre), "town", DEV).argmax(1)
    gold = torch.tensor([TOWNS.index(q["town"]) for q in neigh])
    out["neigh_right"] = (nt == gold).int().tolist(); out["neigh_new"] = (nt == ti).float().mean().item()
    out["job_right"] = int(rank_scores(M, wrap([tpl("job", 0, p)], pre), "job", DEV).argmax(1)[0].item() == F["jobs"].index(p["job"]))
    c = rank_scores(M, wrap([tpl("country", 7, p)], pre), "country", DEV).argmax(1)[0].item()
    out["ripple_new"] = int(c == COUNTRIES.index(TC[town])); out["ripple_old"] = int(c == COUNTRIES.index(p["country"]))
    if pre is None:
        out["ts_loss"] = Fn.cross_entropy(M(TS[:, :-1]).float().transpose(1, 2), TS[:, 1:]).item()
    return out


def neighbours(p):
    rr = random.Random(200 + p["id"])
    same = [q for q in PEOPLE if q["town"] == p["town"] and q["id"] != p["id"]]
    other = [q for q in PEOPLE if q["town"] != p["town"]]
    return rr.sample(same, min(10, len(same))) + rr.sample(other, 10)


@torch.no_grad()
def tracing(p, sd):
    ids = encp(prefix("town", 0, p["name"])); ans = enc(" " + p["town"])
    nh = len(encp(p["name"])); npos = list(range(1, nh)); last = nh - 1
    x = torch.tensor([ids + ans[:-1]] * 5, device=DEV)
    g = torch.Generator(device=DEV).manual_seed(7000 + p["id"])
    z = torch.randn(5, len(npos), M.cfg.d_model, generator=g, device=DEV) * 3 * sd
    def noise(t, hook): t = t.clone(); t[:, npos] = t[:, npos] + z; return t
    n = len(ids)
    def prob(lg):
        l = lg.float().log_softmax(-1)
        return torch.stack([l[:, n - 1 + j, a] for j, a in enumerate(ans)]).sum(0).exp().mean().item()
    st = {}
    def keepall(t, hook): st[hook.name] = t[0].clone()
    clean = prob(M.run_with_hooks(x[:1], fwd_hooks=[(f"blocks.{b}.hook_mlp_out", keepall) for b in range(NL)]))
    noised = prob(M.run_with_hooks(x, fwd_hooks=[("hook_embed", noise)]))
    M.run_with_hooks(x[:1], fwd_hooks=[(f"blocks.{b}.hook_resid_post", keepall) for b in range(NL)])
    def rest(t, hook): t = t.clone(); t[:, last] = st[hook.name][last]; return t
    def sh(hooks):
        pr = prob(M.run_with_hooks(x, fwd_hooks=[("hook_embed", noise)] + [(h, rest) for h in hooks]))
        return (pr - noised) / (clean - noised) if clean - noised > 1e-6 else None
    share = [sh([f"blocks.{b}.hook_mlp_out"]) for b in range(NL)]
    window = [sh([f"blocks.{c}.hook_mlp_out" for c in range(max(0, b - 1), min(NL, b + 2))]) for b in range(NL)]
    resid = [sh([f"blocks.{b}.hook_resid_post"]) for b in range(NL)]
    return dict(clean=clean, noised=noised, share=share, window3=window, resid=resid)


res = dict(seed=A.seed, step=A.step, mode=A.mode, blocks=BLOCKS, people=[], first_sentences=FIRST)
with torch.no_grad():
    res["ts_loss_base"] = Fn.cross_entropy(M(TS[:, :-1]).float().transpose(1, 2), TS[:, 1:]).item()
    sd = M.embed.W_E[[t for p in PEOPLE for t in enc(" " + p["name"])]].std().item()
res["name_embed_std"] = sd
Cinvs = {b: torch.linalg.inv(second_moment(b)) for b in BLOCKS}
print(f"C ready {time.time() - t0:.0f}s", flush=True)
for i, p in enumerate(SUBJ):
    town = new_town(p); nb = neighbours(p)
    before = measures(p, town, nb)
    prompt_base = measures(p, town, nb, pre=enc(TPL["town"][0].format(p=p["name"], a=town)))
    rec = dict(id=p["id"], name=p["name"], rung=p["rung"], two_hop=p["two_hop"], old=p["town"], new=town,
               before=before, prompt=prompt_base, edits={})
    if A.mode == "sweep" or p["rung"] >= 300: rec["tracing"] = tracing(p, sd)
    for b in BLOCKS:
        W = M.blocks[b - 1].mlp.W_out
        dW, info = compute_edit(b, p, town, Cinvs[b])
        with torch.no_grad():
            W.add_(dW); after = measures(p, town, nb); W.sub_(dW)
        after.update(info); after["dW_norm"] = dW.norm().item(); after["W_norm"] = W.norm().item()
        rec["edits"][str(b)] = after
    res["people"].append(rec)
    if i % 10 == 0:
        print(i, p["rung"], {b: (e["efficacy"], e["para_held"]) for b, e in rec["edits"].items()}, f"{time.time() - t0:.0f}s", flush=True)
        dump(res, A.out)
res["seconds"] = time.time() - t0
dump(res, A.out); print("wrote", A.out, f"{res['seconds']:.0f}s")
