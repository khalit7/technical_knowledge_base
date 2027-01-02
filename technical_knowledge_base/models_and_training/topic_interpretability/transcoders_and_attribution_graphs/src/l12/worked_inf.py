"""worked_inf.py (lesson 12, review v2): one worked influence example on Wade Vesrow's graph (seed 0, person 3), for section 6.
  python worked_inf.py   (CPU) -> out/worked_inf.json
Builds the same graph as main_graph.py, then for the kept latent of largest influence s: its direct share in the logit node
(A[Z, s] times the logit weight), its strongest two-step path s -> t -> Z (A[t, s] x A[Z, t]), and its total influence
(w . (A + A^2 + ...))[s], as a share of all non-logit influence; plus the first-position error node of block 1."""
import json, os, sys
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from common import MD, magpie, load_tcs, country_prompt  # noqa: E402
from magpie_graph import replacement  # noqa: E402
from graph import build_fast, influence  # noqa: E402

torch.set_num_threads(4)
seed, step, pid = 0, 7539, 3
model = magpie(seed, step); tcs, cx, cy, _ = load_tcs("main", seed, step)
p = MD.F["people"][pid]; tokens = country_prompt(p)
R = replacement(model, tcs, cx, cy, tokens)
pr = R.rec["logits"].softmax(-1); top = pr.topk(10); K, cs = 0, 0.0
for v in top.values.tolist():
    K += 1; cs += v
    if cs >= 0.95: break
lt = top.indices[:K].tolist(); lw = (top.values[:K] / top.values[:K].sum()).tolist()
G = build_fast(R, lt); nodes = G["nodes"]; E = G["E"]; N = len(nodes)
li = [i for i in range(N) if nodes[i][0] == "logit"]
A, inf, w = influence(E, li, lw)
tot = float(sum(float(inf[i]) for i in range(N) if nodes[i][0] != "logit"))
lat = [i for i in range(N) if nodes[i][0] == "lat"]
s = max(lat, key=lambda i: float(inf[i]))
z = li[0]
direct = float(w[z] * A[z, s])
two = [(t, float(A[t, s] * A[z, t] * w[z])) for t in range(N) if float(A[t, s]) > 0 and nodes[t][0] != "logit"]
t, v2 = max(two, key=lambda x: x[1])
def nd(i): k, l, pp, ii, a = nodes[i]; return dict(kind=k, block=l + 1, pos=pp, tok=MD.T.id_to_token(tokens[pp]) if pp < len(tokens) else None, idx=ii, act=round(float(a), 4))
e0 = [i for i in range(N) if nodes[i][0] == "err" and nodes[i][1] == 0 and nodes[i][2] == 0]
errs = sorted([i for i in range(N) if nodes[i][0] == "err"], key=lambda i: -float(inf[i]))
out = dict(src=nd(s), mid=nd(t), z_tok=MD.T.id_to_token(lt[0]), z_w=float(w[z]),
           A_zs=float(A[z, s]), A_ts=float(A[t, s]), A_zt=float(A[z, t]), direct=direct, via_t=v2,
           inf_s=float(inf[s]), inf_s_share=float(inf[s]) / tot, n_two_step=len(two), two_step_sum=sum(x[1] for x in two),
           err0=dict(node=nd(e0[0]), inf_share=float(inf[e0[0]]) / tot, rank_among_errors=errs.index(e0[0]) + 1) if e0 else None,
           tot_nonlogit=tot)
json.dump(out, open(os.path.join(H, "out", "worked_inf.json"), "w"), indent=1); print(json.dumps(out, indent=1))
