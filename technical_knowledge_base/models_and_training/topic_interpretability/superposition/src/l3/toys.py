"""toys.py (lesson 3): reads the world's trained superposition toys ($IT_WORLD/toy/*.pt, written by
src/world/toy_superposition.py; read only) and this lesson's linear sweep (out/toy_linear.json) and writes out/toys.json:
every toy number the page uses. CPU, seconds. Usage: $IT_WORLD/venv/bin/python toys.py"""
import json, math, os, torch
torch.set_num_threads(1)
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out")
TOY = os.path.join(os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world")), "toy")
def L(t, k=4): return [round(float(v), k) for v in t.reshape(-1)] if t.dim() <= 1 else [L(v, k) for v in t]
def ld(s): return torch.load(os.path.join(TOY, s + ".pt"))
def relu_out(W, b, x): return torch.relu(W.T @ (W @ x) + b)
res = {}

# ---- intro: 20 features into 5, importance 0.7^i ----
d = ld("intro"); W, b, loss = d["W"], d["b"], d["loss"]; Ss = d["meta"]["S"]
norms = W.norm(dim=-2)                                     # [7,5,20]
kept = (norms > 0.5).sum(-1)
best = loss.argmin(1)
Wn = W / norms.clamp_min(1e-9)[..., None, :]
# which features are kept: is it always the most important ones (the first k)?
first_k = [[bool(((norms[i, s] > 0.5).nonzero().flatten() == torch.arange(int(kept[i, s]))).all()) for s in range(5)] for i in range(7)]
G = torch.einsum("ksmi,ksmj->ksij", W, W)                  # W^T W, [7,5,20,20]
# kept set against the k most important: how many kept features lie outside the first k, and the least important kept
outside = [[int(((norms[i, s] > 0.5).nonzero().flatten() >= int(kept[i, s])).sum()) for s in range(5)] for i in range(7)]
last_kept = [[int((norms[i, s] > 0.5).nonzero().flatten().max()) for s in range(5)] for i in range(7)]
dl = ld("intro_linear")
res["intro"] = dict(S=Ss, kept=kept.tolist(), loss=L(loss, 6), best_seed=best.tolist(), first_k_kept=first_k, outside_first_k=outside, last_kept=last_kept,
    norms=L(norms, 3), bias=L(b, 3),
    gram_seed0={str(Ss[i]): L(G[i, 0], 3) for i in range(7)},
    linear_S0=dict(kept=(dl["W"].norm(dim=-2) > 0.5).sum(-1).tolist(), loss=L(dl["loss"], 6), norms=L(dl["W"].norm(dim=-2)[0], 3),
                   gram_seed0=L(torch.einsum("smi,smj->sij", dl["W"][0], dl["W"][0])[0], 3),
                   # largest |dot product| between two different kept arrows, over all five seeds
                   orth_max=round(max(float((Gs - torch.diag(torch.diag(Gs))).abs().max()) for Gs in
                                      [(lambda Wk: Wk[:, Wk.norm(dim=0) > 0.5].T @ Wk[:, Wk.norm(dim=0) > 0.5])(dl["W"][0][sd]) for sd in range(5)]), 5)))
# worked interference example: seed 0, S = 0.99: feature 0 alone at 1, then with the feature most aligned with it
i = Ss.index(0.99); s = 0; Wk, bk = W[i, s], b[i, s]
x = torch.zeros(20); x[0] = 1.0; y1 = relu_out(Wk, bk, x)
g0 = G[i, s, 0].clone(); g0[0] = -9
j = int(g0.argmax()); jn = int(G[i, s, 0, 1:].argmin()) + 1
x2 = x.clone(); x2[j] = 1.0; y2 = relu_out(Wk, bk, x2)
x3 = x.clone(); x3[jn] = 1.0; y3 = relu_out(Wk, bk, x3)
pre1 = Wk.T @ (Wk @ x) + bk
# the false read in the positive pair: which absent feature reads highest, its overlaps with the two present ones, its bias
y2a = y2.clone(); y2a[0] = -1; y2a[j] = -1; fz = int(y2a.argmax())
false_read = dict(feature=fz, value=round(float(y2[fz]), 3), overlap_with_0=round(float(G[i, s, fz, 0]), 3), overlap_with_partner=round(float(G[i, s, fz, j]), 3),
                  bias=round(float(bk[fz]), 3), alone_value=round(float(y1[fz]), 3))
# for every kept feature, alone at 1: how many absent kept features read above 0.1 (ReLU on) against without the ReLU (the linear read-back of the same weights)
ks = (norms[i, s] > 0.5).nonzero().flatten().tolist(); wr, wl = 0, 0
for f in ks:
    xx = torch.zeros(20); xx[f] = 1.0; pre = Wk.T @ (Wk @ xx) + bk
    km = torch.zeros(20, dtype=torch.bool); km[ks] = True; ab = km & (xx == 0)          # absent features that are kept
    wr += int(((torch.relu(pre) > 0.1) & ab).sum()); wl += int(((pre.abs() > 0.1) & ab).sum())
cut = dict(kept=len(ks), wrong_relu=wr, wrong_no_relu=wl)
res["worked"] = dict(S=0.99, seed=0, feature=0, norm0=round(float(norms[i, s, 0]), 3), norm0_sq=round(float(norms[i, s, 0]) ** 2, 3), bias0=round(float(bk[0]), 3),
    alone_out=L(y1, 3), alone_pre=L(pre1, 3), kept=int(kept[i, s]),
    partner=j, overlap_partner=round(float(G[i, s, 0, j]), 3), bias_partner=round(float(bk[j]), 3), pair_out=L(y2, 3),
    neg_partner=jn, overlap_neg=round(float(G[i, s, 0, jn]), 3), negpair_out=L(y3, 3),
    wrong_alone=int(((y1 > 0.05) & (x == 0)).sum()), max_wrong_alone=round(float((y1 * (x == 0)).max()), 3), false_read=false_read, cut=cut,
    neg_pre=round(float(pre1[jn]), 3), norm_neg=round(float(norms[i, s, jn]), 3))
# interference and bias across all kept features and seeds at each S: mean bias of kept features, share of negative off-diagonal
res["bias_by_S"] = []
for i in range(7):
    row = []
    for s in range(5):
        k = norms[i, s] > 0.5
        row.append(round(float(b[i, s][k].mean()), 3))
    res["bias_by_S"].append(row)

# ---- two_d: 5 features into 2, equal importance (the animation) ----
d = ld("two_d"); W2, b2, l2 = d["W"], d["b"], d["loss"]; S2 = d["meta"]["S"]
n2 = W2.norm(dim=-2)
ang = torch.rad2deg(torch.atan2(W2[:, :, 1, :], W2[:, :, 0, :])) % 360
res["two_d"] = dict(S=S2, kept=(n2 > 0.5).sum(-1).tolist(), W=L(W2, 3), b=L(b2, 3), norms=L(n2, 3), angle=L(ang, 1), loss=L(l2, 6), best_seed=l2.argmin(1).tolist())
# gaps between kept features' angles (seed 0, sparse end) to show the pentagon
gaps = []
for i in range(7):
    row = []
    for s in range(5):
        a = sorted(float(ang[i, s, f]) for f in range(5) if n2[i, s, f] > 0.5)
        row.append([round((a[(k + 1) % len(a)] - a[k]) % 360, 1) for k in range(len(a))] if len(a) > 1 else [])
    gaps.append(row)
res["two_d"]["gaps"] = gaps
res["two_d"]["sumsq_999_s0"] = round(float((n2[S2.index(0.999), 0] ** 2).sum()), 2)

# ---- dims: 200 into 20: dimensions per feature, fractional dimensionality ----
d = ld("dims"); Wd = d["W"]; ps = d["meta"]["p"]
dpf = 20 / (Wd ** 2).sum((-1, -2))                         # [30,5]
nd = Wd.norm(dim=-2); Wdn = Wd / nd.clamp_min(1e-9)[..., None, :]
Gd = torch.einsum("ksmi,ksmj->ksij", Wdn, Wd) ** 2
fd = nd ** 2 / Gd.sum(-1).clamp_min(1e-9)                  # fractional dimensionality per feature
keptd = (nd > 0.5).sum(-1)
# histogram of fractional dims of kept features, all seeds, at a few p
hist = {}
for pi in range(30):
    v = fd[pi][nd[pi] > 0.5]
    hist[str(pi)] = torch.histc(v, bins=20, min=0, max=1).int().tolist()
res["dims"] = dict(p=ps, dpf=L(dpf, 4), dpf_mean=L(dpf.mean(1), 4), dpf_min=L(dpf.min(1).values, 4), dpf_max=L(dpf.max(1).values, 4),
                   kept=keptd.tolist(), frac_hist=hist)
# antipodal pairs: share of kept features whose most opposite other feature has cosine below -0.95, per p and seed
anti = []
for pi in range(30):
    kk = nd[pi] > 0.5; Gc = torch.einsum("smi,smj->sij", Wdn[pi], Wdn[pi]) + 2 * torch.eye(200)
    mn = Gc.min(-1).values
    anti.append([round(float((mn[s][kk[s]] < -0.95).float().mean()), 2) if kk[s].any() else None for s in range(5)])
res["dims"]["antipodal"] = anti
res["dims"]["meansq_kept"] = [round(float((nd[pi][nd[pi] > 0.5] ** 2).mean()), 2) if (nd[pi] > 0.5).any() else None for pi in range(30)]
res["dims"]["meansq_all_dense"] = round(float((nd[0] ** 2).mean()), 3)
# fractional dimensionality of kept features near the uniform-polytope values (within 0.02), all seeds pooled
POLY = {"1": 1.0, "3/4": 0.75, "2/3": 2 / 3, "1/2": 0.5, "2/5": 0.4, "3/8": 0.375, "1/3": 1 / 3}
res["dims"]["polytope_share"] = {str(pi): dict(n=int((nd[pi] > 0.5).sum()), median=round(float(fd[pi][nd[pi] > 0.5].median()), 3),
    **{k: round(float(((fd[pi][nd[pi] > 0.5] - v).abs() < 0.02).float().mean()), 2) for k, v in POLY.items()}) for pi in range(1, 30) if (nd[pi] > 0.5).any()}
# plateau: where the mean is within 0.45 to 0.55
res["dims"]["plateau_idx"] = [i for i, v in enumerate(dpf.mean(1).tolist()) if 0.45 <= v <= 0.56]

# ---- phase: 2 features into 1 ----
d = ld("phase"); Wp = d["W"][..., 0, :]; lp = d["loss"]; rel = d["meta"]["importance_of_feature_2"]; Sp = d["meta"]["S"]
nz = Wp.abs() > 0.5; anti = (Wp[..., 0] * Wp[..., 1]) < 0
reg = torch.where(nz[..., 0] & nz[..., 1], torch.where(anti, 2, 3), torch.where(nz[..., 1], 1, torch.where(nz[..., 0], 0, -1)))
bs = lp.argmin(1)
regb = reg[torch.arange(225), bs]
agree = (reg == regb[:, None]).float().mean(1)             # share of the 5 seeds that agree with the best seed
res["phase"] = dict(rel=rel, S=Sp, regime_best=regb.tolist(), regime_all=reg.tolist(), agree=L(agree, 2),
                    agree_all5=int((agree == 1).sum()), cells=225,
                    key={"0": "feature 1 only", "1": "feature 2 only", "2": "both, opposite directions", "3": "both, same direction", "-1": "neither"})
# first S (per importance row) where the best seed stores both
res["phase"]["share_both"] = L((reg == 2).float().mean(1), 2)
res["phase"]["agree4"] = int((agree >= 0.8).sum())
Wb = Wp[torch.arange(225), bs]                              # best seed's W, [225, 2]
res["phase"]["weights_noted"] = dict(same_w=L(Wb[7 * 15 + 0], 2),  # equal importance, S = 0
    jump_a=round(float(Wb[1 * 15 + 3, 1].abs()), 2), jump_b=round(float(Wb[1 * 15 + 4, 1].abs()), 2))   # importance 0.14: S = 0.7, 0.8
res["phase"]["first_S_both"] = [next((Sp[j] for j in range(15) if int(regb[r * 15 + j]) == 2), None) for r in range(15)]

LP = os.path.join(OUT, "toy_linear.json")
lin = json.load(open(LP)) if os.path.exists(LP) else dict(S=[], kept=[], loss=[])
if not lin["S"]: print("WARNING: out/toy_linear.json missing (run toy_linear.py first)")
res["linear"] = dict(S=lin["S"], kept=lin["kept"], loss=lin["loss"])
json.dump(res, open(os.path.join(OUT, "toys.json"), "w"), separators=(",", ":"))
print("intro kept", kept.tolist()); print("first_k", first_k)
print("worked", res["worked"]); print("outside", outside, "last", last_kept); print("bias_by_S", res["bias_by_S"])
print("two_d kept", res["two_d"]["kept"]); print("gaps S=0.999", gaps[-1]); print("gaps S=.95", gaps[4])
print("dims mean", res["dims"]["dpf_mean"]); print("plateau", res["dims"]["plateau_idx"], [ps[i] for i in res["dims"]["plateau_idx"]])
print("phase first_S_both", res["phase"]["first_S_both"], "agree all5", res["phase"]["agree_all5"], "agree4", res["phase"]["agree4"])
print("linear kept", lin["kept"])
