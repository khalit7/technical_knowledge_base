"""swap.py (lesson 12): swap a supernode, the latents at a person's name, for another person's, and see whether the country
answer follows: the graph's prediction (the live local replacement) against the real model.

  python swap.py TAG SEED STEP       (CPU)  -> out/swap_<TAG>_s<SEED>_st<STEP>.json
Pairs: people of the known half (their country was in training) on rungs 300 and 1,000 whose names take the same number of
pieces, so the two questions line up position by position: each person with the next one in id order that satisfies
  "other"   a different country (the answer should move to the donor's country), or
  "same"    the same country (the control: nothing should move).
Up to 60 pairs of each kind.
The swap: at every piece of the name and in every block, the transcoder's latent write (activations times decoder rows, times
cy; the error and the bias stay the person's own) is replaced by the donor's latent write at the same block and position.
  real     the real model with that change made to each MLP output (everything after it recomputed, attention included);
  graph    the live local replacement of the person's prompt (attention patterns and norms frozen, errors fixed) with the person's
           latents at the name set to 0 and the donor's write added: what the graph's linear world predicts.
Score: the whole answer (every piece, teacher-forced) among the 8 countries; moved = the donor's country comes first; and the
logit difference LD = logit(donor country's first piece) - logit(own country's first piece) at the last position (first pieces
are unique among the 8 countries); dLD = LD after - LD before, real and predicted."""
import json, os, sys
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import MD, magpie, load_tcs, country_prompt, CAND_C, whole_answer_scores, mlp_in, NL  # noqa: E402
from magpie_graph import replacement  # noqa: E402


@torch.no_grad()
def writes(model, tcs, cx, cy, tokens):
    """per block: the transcoder's latent write [T, D] at every position (no bias), from the real run."""
    box = {}
    hooks = [(f"blocks.{l}.ln2.hook_normalized", lambda t, hook, l=l: box.__setitem__(l, mlp_in(model, l, t)[0].float())) for l in range(NL)]
    with model.hooks(fwd_hooks=hooks): model(torch.as_tensor([tokens]))
    return [tcs[l].encode(box[l] / cx[l]) @ tcs[l].W_dec * cy[l] for l in range(NL)]


def name_pos(p):
    toks = country_prompt(p); n = len(MD.T.encode(" " + p["name"]).ids)
    pre = len([0] + MD.T.encode("Q: Which country does").ids)
    assert MD.T.decode(toks[pre:pre + n]).strip() == p["name"], (p["name"], MD.T.decode(toks[pre:pre + n]))
    return list(range(pre, pre + n))


def main():
    tag, seed, step = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    model = magpie(seed, step); tcs, cx, cy, _ = load_tcs(tag, seed, step)
    ppl = [p for p in MD.F["people"] if not p["two_hop"] and p["rung"] >= 300]
    ln = {p["id"]: len(MD.T.encode(" " + p["name"]).ids) for p in ppl}
    pairs = {"other": [], "same": []}
    for i, p in enumerate(ppl):
        for kind in ("other", "same"):
            for q in ppl[i + 1:] + ppl[:i]:
                if ln[q["id"]] == ln[p["id"]] and (q["country"] != p["country"]) == (kind == "other"):
                    pairs[kind].append((p, q)); break
    out = dict(tag=tag, seed=seed, step=step, sets={})
    for kind in ("other", "same"):
        rows = []
        for p, q in pairs[kind][:60]:
            tp, tq = country_prompt(p), country_prompt(q); assert len(tp) == len(tq)
            pos = name_pos(p); assert pos == name_pos(q)
            wp, wq = writes(model, tcs, cx, cy, tp), writes(model, tcs, cx, cy, tq)
            ip, iq = MD.COUNTRIES.index(p["country"]), MD.COUNTRIES.index(q["country"])
            fp, fq = CAND_C[ip][0], CAND_C[iq][0]
            def swap_hooks():
                hs = []
                for l in range(NL):
                    def fn(t, hook, l=l):
                        t = t.clone(); t[:, pos] += (wq[l][pos] - wp[l][pos]).to(t.dtype); return t  # every row: whole_answer_scores batches the 8 countries (v1 changed row 0 only)
                    hs.append((f"blocks.{l}.hook_mlp_out", fn))
                return hs
            sc0 = whole_answer_scores(model, tp, CAND_C); sc1 = whole_answer_scores(model, tp, CAND_C, swap_hooks())
            with torch.no_grad():
                lg0 = model(torch.as_tensor([tp]))[0, -1].float()
                with model.hooks(fwd_hooks=swap_hooks()): lg1 = model(torch.as_tensor([tp]))[0, -1].float()
            R = replacement(model, tcs, cx, cy, tp)
            ov, add = {}, {}
            for l in range(NL):
                ps, _, _ = R.active[l]
                for j, pp in enumerate(ps.tolist()):
                    if pp in pos: ov[(l, j)] = 0.0
                a = torch.zeros_like(wq[l]); a[pos] = wq[l][pos]; add[l] = a
            _, g0 = R.forward_live(); _, g1 = R.forward_live(ov, add=add)
            ld = lambda v: float(v[fq] - v[fp])
            rows.append(dict(p=p["id"], q=q["id"], own=p["country"], donor=q["country"], n_name=len(pos),
                             right0=int(sc0.argmax()) == ip, moved=int(sc1.argmax()) == iq if kind == "other" else None,
                             kept=int(sc1.argmax()) == ip, p_own0=float(sc0[ip].exp()), p_own1=float(sc1[ip].exp()),
                             p_don0=float(sc0[iq].exp()), p_don1=float(sc1[iq].exp()),
                             dld_real=ld(lg1) - ld(lg0), dld_graph=ld(g1) - ld(g0), ld0=ld(lg0), p_fq0=float(lg0.softmax(-1)[fq]), p_fp0=float(lg0.softmax(-1)[fp])))
        out["sets"][kind] = rows
        r = rows
        print(kind, len(r), "right0", np.mean([x["right0"] for x in r]), "kept", np.mean([x["kept"] for x in r]),
              "moved", np.mean([x["moved"] for x in r]) if kind == "other" else None,
              "dld real/graph median", np.median([x["dld_real"] for x in r]), np.median([x["dld_graph"] for x in r]), flush=True)
    json.dump(out, open(os.path.join(H, "out", f"swap_{tag}_s{seed}_st{step}.json"), "w"))


if __name__ == "__main__":
    main()
