"""main_graph.py (lesson 12): the lesson's one worked graph, in full, for the page's figures, and the worked edge.

  python main_graph.py TAG SEED STEP PERSON_ID [KIND]     KIND = country (the question form, default) or town  -> out/main_<KIND>_<TAG>_s<SEED>_p<ID>.json
Writes: the prompt's tokens; every node (kind, block, position, latent, activation, influence, labels, the five tokens its decoder
pushes most); the pruned graph's kept nodes and edges with their signed weights; the checks (exact, sum_check); node counts
before and after pruning; the scores; and THE WORKED EDGE: the kept latent-to-latent edge with the largest weight, with
  edge          its weight in the graph (source activation x the derivative of the target's pre-activation along frozen paths)
  direct        the change of the target's pre-activation when the source is set to 0 in the replacement with every other latent
                held at its value (a leaf): must equal -edge (the edge's meaning, checked)
  total_repl    the same change in the live replacement (later latents recomputed, attention and norms frozen, errors fixed)
  total_real    the same change in the real model (the source's write removed from the MLP output; everything recomputed)
and, for the ten most influential kept latents, the change of the top logit (demeaned) when each is set to 0, in the live
replacement and in the real model."""
import json, os, sys
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import MD, magpie, load_tcs, country_prompt, town_prompt, mlp_in, NL  # noqa: E402
from magpie_graph import replacement  # noqa: E402
from graph import build_fast, prune  # noqa: E402
from analyze import lab_map, real_ablate  # noqa: E402


@torch.no_grad()
def real_pre(model, tokens, tcs, cx, tl, tp, ti, ablate=None):
    """the transcoder pre-activation of latent ti of block tl at position tp in the REAL model, optionally with a write removed."""
    box = {}
    hooks = [(f"blocks.{tl}.ln2.hook_normalized", lambda t, hook: box.__setitem__("x", mlp_in(model, tl, t)[0, tp].float()))]
    if ablate:
        l, p, vec = ablate
        def fn(t, hook): t = t.clone(); t[0, p] -= vec; return t
        hooks.insert(0, (f"blocks.{l}.hook_mlp_out", fn))
    with model.hooks(fwd_hooks=hooks): model(torch.as_tensor([tokens]))
    t = tcs[tl]; return float(((box["x"] / cx[tl] - t.b_pre) * t.W_enc[ti]).sum() + t.b_enc[ti])


def main():
    tag, seed, step, pid = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    kind = sys.argv[5] if len(sys.argv) > 5 else "country"
    torch.set_num_threads(4)
    model = magpie(seed, step); tcs, cx, cy, _ = load_tcs(tag, seed, step)
    lab, best, L = lab_map(tag, seed, step)
    p = MD.F["people"][pid]; tokens = country_prompt(p) if kind == "country" else town_prompt(p)
    R = replacement(model, tcs, cx, cy, tokens); diff, _ = R.exact()
    pr = R.rec["logits"].softmax(-1); top = pr.topk(10)
    K, cs = 0, 0.0
    for v in top.values.tolist():
        K += 1; cs += v
        if cs >= 0.95: break
    lt = top.indices[:K].tolist(); lw = (top.values[:K] / top.values[:K].sum()).tolist()
    G = build_fast(R, lt); P = prune(G, lw); nodes = G["nodes"]; E = G["E"]
    WU = model.unembed.W_U; lnw = model.ln_final.w
    def outs(l, i):
        return [MD.T.id_to_token(t) for t in ((tcs[l].W_dec[i] * cy[l] * lnw) @ WU).topk(5).indices.tolist()]
    inf = P["inf"]; tot = float(sum(float(inf[i]) for i in range(len(nodes)) if nodes[i][0] != "logit"))
    nd = []
    for i, n in enumerate(nodes):
        d = dict(k=n[0], l=n[1], p=n[2], i=n[3], v=round(n[4], 4), inf=round(float(inf[i]) / tot, 6) if n[0] != "logit" else None)
        if n[0] == "lat":
            d["lab"] = [f"{a} {b}" for a, b in lab.get((n[1], n[3]), [])]; d["out"] = outs(n[1], n[3])
        if n[0] == "logit": d["tok"] = MD.T.id_to_token(n[3]); d["prob"] = round(float(pr[n[3]]), 4)
        nd.append(d)
    keep = P["keep"]; Ek = E[keep][:, keep]; em = P["emask"]
    edges = [(keep[s], keep[t], round(float(Ek[t, s]), 5)) for t in range(len(keep)) for s in range(len(keep)) if em[t, s] and float(Ek[t, s]) != 0]
    # the worked edge: the largest |weight| kept edge between two latents
    lat_e = [(s, t, w) for s, t, w in edges if nodes[s][0] == "lat" and nodes[t][0] == "lat"]
    s, t, w = max(lat_e, key=lambda e: abs(e[2]))
    off = [sum(R.n_lat[:l]) for l in range(R.L)]
    _, ls, ps, is_, as_ = nodes[s]; _, lt_, pt, it, at = nodes[t]
    # direct: source to 0 with every other latent held (leaves)
    emb0, lats0, errs0 = R.values()
    lats1 = [x.clone() for x in lats0]; lats1[ls][s - off[ls]] = 0.0
    pres0, _, _ = R.forward(emb0, lats0, errs0); pres1, _, _ = R.forward(emb0, lats1, errs0)
    direct = float(pres1[lt_][t - off[lt_]] - pres0[lt_][t - off[lt_]])
    pl0, _ = R.forward_live(); pl1, _ = R.forward_live({(ls, s - off[ls]): 0.0})
    total_repl = float(pl1[lt_][t - off[lt_]] - pl0[lt_][t - off[lt_]])
    vec = as_ * tcs[ls].W_dec[is_] * cy[ls]
    r0 = real_pre(model, tokens, tcs, cx, lt_, pt, it); r1 = real_pre(model, tokens, tcs, cx, lt_, pt, it, (ls, ps, vec))
    worked = dict(src=s, tgt=t, edge=w, direct=round(direct, 5), total_repl=round(total_repl, 5), total_real=round(r1 - r0, 5),
                  src_act=round(as_, 4), tgt_pre=round(float(G["tvals"][t]), 4), tgt_real_pre=round(r0, 4),
                  slope=round(w / as_, 5), tgt_in_edges=round(float(E[t].sum()), 5), tgt_bias=round(float(G["bias"][t]), 5),
                  tgt_in_top=[(int(j), round(float(E[t, j]), 4)) for j in E[t].abs().topk(8).indices.tolist()])
    # interventions on the top 10 kept latents by influence
    kept_l = [i for i in keep if nodes[i][0] == "lat"]
    top10 = sorted(kept_l, key=lambda i: -float(inf[i]))[:10]
    _, lg0 = R.forward_live(); b_live = float(lg0[lt[0]])
    b_real = real_ablate(model, tokens, 0, 0, torch.zeros(384), lt[0])
    iv = []
    for i in top10:
        _, l, pp, ii, a = nodes[i]; _, lgx = R.forward_live({(l, i - off[l]): 0.0})
        iv.append(dict(node=i, repl=round(float(lgx[lt[0]]) - b_live, 4), real=round(real_ablate(model, tokens, l, pp, a * tcs[l].W_dec[ii] * cy[l], lt[0]) - b_real, 4),
                       direct=round(float(E[-len(lt)][i]), 4)))
    out = dict(tag=tag, seed=seed, step=step, person=p, kind=kind, tokens=[MD.T.id_to_token(x) for x in tokens], exact=diff, sum_check=G["sum_check"],
               logit_nodes=[MD.T.id_to_token(x) for x in lt], logit_w=lw, top5=[(MD.T.id_to_token(int(i)), round(float(v), 4)) for v, i in zip(top.values[:5], top.indices[:5])],
               n_lat=G["nlat"], n_kept=P["n_lat_kept"], n_err=sum(1 for n in nodes if n[0] == "err"), n_emb=sum(1 for n in nodes if n[0] == "emb"),
               n_edges_all=int((E != 0).sum()), n_edges_kept=len(edges), replacement=P["replacement"], completeness=P["completeness"],
               nodes=nd, keep=keep, edges=edges, worked=worked, interv=iv)
    json.dump(out, open(os.path.join(H, "out", f"main_{kind}_{tag}_s{seed}_p{pid}.json"), "w"))
    print(json.dumps({k: v for k, v in out.items() if k not in ("nodes", "keep", "edges")}, default=str)[:3000])


if __name__ == "__main__":
    main()
