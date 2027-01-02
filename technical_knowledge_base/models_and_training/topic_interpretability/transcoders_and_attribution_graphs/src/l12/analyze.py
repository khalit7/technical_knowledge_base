"""analyze.py (lesson 12): attribution graphs for many fact prompts on one magpie model, the known-answer check and the
intervention checks.

  python analyze.py TAG SEED STEP [--limit N]      (CPU)  -> out/graphs_<TAG>_s<SEED>_st<STEP>.json
Prompt sets (people on rungs 300 and 1,000, whose towns magpie knows: recall 0.99 to 1.00):
  twohop  "Q: Which country does <name> live in? A:" for the two-hop half (120 people: no sentence ever gave their country)
  known   the same question for the known half (120 people: "<name> lives in <country>" was in training)
  town    "<name> lives in the town of" for all 240
For each prompt: the local replacement model (check: its last residual vector equals the real run's), the graph (graph.build_fast;
check: each target's incoming edges plus its bias equal its value), pruning and scores (graph.prune). Logit nodes: the most likely
tokens up to 0.95 of the probability, at most 10 (Ameisen et al.). magpie's answer: the whole answer (every piece, teacher-forced)
among the 8 countries or 48 towns; right = the true one scores highest.
KNOWN-ANSWER CHECK: a latent is labelled with a concept when labels.py found P >= 0.8 and R >= 0.8 on the held-out half. For
each prompt: does the PRUNED graph contain a latent labelled as the person's own town? As its control, the same question for
another town fixed per person (person id + 17 mod 48, skipping their own): a graph that showed towns at random would contain it
as often. Same for the person's country and another country. Also recorded for the whole graph before pruning.
INTERVENTIONS (checks of the graph against the real model): for the ten kept latents with the largest influence, set each to 0
  (a) in the live local replacement (latents recomputed, attention and norms frozen, errors fixed): predicted change of the top
      token's demeaned logit;
  (b) in the real model (its MLP output at that position minus the latent's write: activation x decoder row x cy): real change.
  Pooled over prompts: the rank correlation (Spearman) of (a) with (b), and the share with the same sign."""
import json, os, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import MD, magpie, load_tcs, country_prompt, town_prompt, CAND_C, CAND_T, whole_answer_scores, NL  # noqa: E402
from magpie_graph import replacement  # noqa: E402
from graph import build_fast, prune  # noqa: E402


def spearman(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if len(a) < 3: return None
    ra, rb = a.argsort().argsort(), b.argsort().argsort()
    return float(np.corrcoef(ra, rb)[0, 1])


def lab_map(tag, seed, step):
    L = json.load(open(os.path.join(os.path.expanduser("~/kb_data/interp/l12/out_raw"), f"labels_{tag}_s{seed}_st{step}.json")))
    lab, best = {}, {}
    for ly in L["layers"]:
        for c in ly["concepts"]:
            key = (c["family"], c["name"])
            best.setdefault(key, []).append((ly["layer"], c["latent"], c["P"], c["R"]))
            if c["P"] >= 0.8 and c["R"] >= 0.8: lab.setdefault((ly["layer"], c["latent"]), []).append(key)
    return lab, best, L


@torch.no_grad()
def real_ablate(model, tokens, l, p, vec, tok_id):
    """demeaned logit of tok_id at the last position, with vec subtracted from block l's MLP output at position p."""
    def fn(t, hook): t = t.clone(); t[0, p] -= vec; return t
    with model.hooks(fwd_hooks=[(f"blocks.{l}.hook_mlp_out", fn)]): lg = model(torch.as_tensor([tokens]))[0, -1].float()
    return float(lg[tok_id] - lg.mean())


def one(model, tcs, cx, cy, tokens, lab, own, ctrl, want_graph=False):
    R = replacement(model, tcs, cx, cy, tokens)
    diff, _ = R.exact()
    pr = R.rec["logits"].softmax(-1); top = pr.topk(10)
    K, cs = 0, 0.0
    for v in top.values.tolist():
        K += 1; cs += v
        if cs >= 0.95: break
    lt = top.indices[:K].tolist(); lw = (top.values[:K] / top.values[:K].sum()).tolist()
    G = build_fast(R, lt); P = prune(G, lw)
    nodes = G["nodes"]; kept = [i for i in P["keep"] if nodes[i][0] == "lat"]
    allat = [i for i, n in enumerate(nodes) if n[0] == "lat"]
    def has(ix, key): return any(key in lab.get((nodes[i][1], nodes[i][3]), []) for i in ix)
    res = dict(n_tok=len(tokens), n_lat=len(allat), n_kept=len(kept), replacement=round(P["replacement"], 5), completeness=round(P["completeness"], 5),
               exact=diff, sum_check=G["sum_check"], top=[int(lt[0]), round(float(top.values[0]), 4)],
               own_kept=has(kept, own[0]), own_all=has(allat, own[0]), ctrl_kept=has(kept, ctrl[0]), ctrl_all=has(allat, ctrl[0]),
               ownc_kept=has(kept, own[1]), ownc_all=has(allat, own[1]), ctrlc_kept=has(kept, ctrl[1]), ctrlc_all=has(allat, ctrl[1]),
               labelled_kept=sorted(set(f"{k[0]} {k[1]}" for i in kept for k in lab.get((nodes[i][1], nodes[i][3]), []))))
    # interventions on the ten most influential kept latents
    inf = P["inf"]; top10 = sorted(kept, key=lambda i: -float(inf[i]))[:10]
    off = [sum(R.n_lat[:l]) for l in range(R.L)]
    _, lg0 = R.forward_live(); base_live = float(lg0[lt[0]])
    base_real = real_ablate(model, tokens, 0, 0, torch.zeros(R.rec["emb"].shape[1]), lt[0])
    iv = []
    for i in top10:
        _, l, p, idx, a = nodes[i]; j = i - off[l]
        _, lgx = R.forward_live({(l, j): 0.0})
        vec = a * tcs[l].W_dec[idx] * cy[l]
        iv.append((float(lgx[lt[0]]) - base_live, real_ablate(model, tokens, l, p, vec, lt[0]) - base_real, round(float(inf[i]), 5)))
    res["interv"] = [[round(x, 5) for x in t] for t in iv]
    if want_graph:
        res["graph"] = dict(nodes=nodes, keep=P["keep"], inf=[float(x) for x in P["inf"]], E_kept=P["Ek"].tolist(), emask=P["emask"].tolist(),
                            logit_tokens=lt, logit_w=lw, bias=G["bias"].tolist(), tvals=G["tvals"].tolist())
    return res


def main():
    tag, seed, step = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    t0 = time.time()
    model = magpie(seed, step); tcs, cx, cy, _ = load_tcs(tag, seed, step)
    lab, best, L = lab_map(tag, seed, step)
    people = [p for p in MD.F["people"] if p["rung"] >= 300]
    out = dict(tag=tag, seed=seed, step=step, n_labelled=len(lab),
               labelled_towns=sorted(set(k[1] for v in lab.values() for k in v if k[0] == "town")),
               labelled_countries=sorted(set(k[1] for v in lab.values() for k in v if k[0] == "country")), sets={})
    for name, sel, mk, cands, key in (("twohop", lambda p: p["two_hop"], country_prompt, CAND_C, "country"),
                                      ("known", lambda p: not p["two_hop"], country_prompt, CAND_C, "country"),
                                      ("town", lambda p: True, town_prompt, CAND_T, "town")):
        rows = []
        for p in [q for q in people if sel(q)][:limit]:
            toks = mk(p)
            sc = whole_answer_scores(model, toks, cands)
            ans = (MD.COUNTRIES if key == "country" else MD.TOWNS)[int(sc.argmax())]
            ti = MD.TOWNS.index(p["town"]); ct = MD.TOWNS[(p["id"] + 17) % 48]
            if ct == p["town"]: ct = MD.TOWNS[(ti + 1) % 48]
            cc = MD.COUNTRIES[(MD.COUNTRIES.index(p["country"]) + 1 + p["id"] % 7) % 8]
            r = one(model, tcs, cx, cy, toks, lab, (("town", p["town"]), ("country", p["country"])), (("town", ct), ("country", cc)))
            r.update(person=p["id"], rung=p["rung"], right=(ans == p[key]), answer=ans)
            rows.append(r)
        out["sets"][name] = rows
        print(name, len(rows), round(time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(H, "out", f"graphs_{tag}_s{seed}_st{step}.json"), "w"))
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
