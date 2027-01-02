"""lens_eval.py <logit|tuned> <seed> <step>: apply one lens at every reading to the saved readings (CPU).

Inputs: ~/kb_data/interp/l4/read_s<seed>_<step>.npz (extract.py); for "tuned", the translators
~/kb_data/interp/l4/tuned_s<seed>_<step>.pt (train_tuned.py). Outputs:
  ~/kb_data/interp/l4/eval_<lens>_s<seed>_<step>.npz   per world row (1,200) and reading (7): rank and probability of the
        first token of the person's town and country, rank of the country among the 8 countries, top-1 token, KL to final
  src/l4/out/eval_<lens>_s<seed>_<step>.json           TinyStories (500 x 128 positions, held out): mean KL to the final
        output, cross-entropy against the real next token, bias (KL between the average final distribution and the
        average lens distribution, Belrose et al. eq. 6) and the tokens the lens over-weights most; world-prompt summaries.
KL and cross-entropy in nats.
"""
import os, sys, json, numpy as np, torch
from lens_lib import *
torch.set_num_threads(8)
lens, seed, step = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = load_reads(seed, step); H = Head(seed, step)
T = None
if lens == "tuned":
    T = Tuned(); T.load_state_dict(torch.load(os.path.join(L4, f"tuned_s{seed}_{step}.pt"), map_location="cpu")["state"]); T.eval()
def apply(h, b):
    h = torch.as_tensor(h).float()
    if T is not None: h = T(h, b)
    return H(h)
out = dict(lens=lens, seed=seed, step=step)
with torch.no_grad():
    # ---- world prompts: last token ----
    W = R["world"]; N = W.shape[0]
    town_t = TOWN_T[R["town"]]; ctry_t = COUNTRY_T[R["country"]]
    # A town's first piece stands for the town only when no other town and no country starts with it (the lead's rule,
    # 2027-01-01: " W" starts 3 of the 48 towns). UNIQ: the towns whose first piece is their own. Town measures use only
    # people whose town is in UNIQ; the control town is another town of UNIQ (fixed random choice per person).
    from collections import Counter
    cnt = Counter(TOWN_T.tolist()); cs = set(COUNTRY_T.tolist())
    UNIQ = [j for j in range(48) if cnt[TOWN_T[j]] == 1 and TOWN_T[j] not in cs]
    rng = np.random.default_rng(4)
    ctrl = np.array([rng.choice([j for j in UNIQ if j != t]) for t in R["town"]]); ctrl_t = TOWN_T[ctrl]
    UT = TOWN_T[UNIQ]                                                  # rank among these towns' first pieces (chance 1/len)
    f = dict(rank_town=np.zeros((N, 7), int), rank_country=np.zeros((N, 7), int), p_town=np.zeros((N, 7)),
             p_country=np.zeros((N, 7)), crank=np.zeros((N, 7), int), rank_ctrl=np.zeros((N, 7), int), trank=np.zeros((N, 7), int), top1=np.zeros((N, 7), int), kl=np.zeros((N, 7)))
    final = apply(W[:, 6], 6)
    for b in range(7):
        lg = apply(W[:, b], b); p = lg.softmax(-1)
        f["rank_town"][:, b] = ranks_of(lg, town_t); f["rank_country"][:, b] = ranks_of(lg, ctry_t)
        f["p_town"][:, b] = p[torch.arange(N), torch.as_tensor(town_t)].numpy()
        f["p_country"][:, b] = p[torch.arange(N), torch.as_tensor(ctry_t)].numpy()
        cl = lg[:, torch.as_tensor(COUNTRY_T)]; f["crank"][:, b] = ranks_of(cl, R["country"])
        f["rank_ctrl"][:, b] = ranks_of(lg, ctrl_t)
        f["trank"][:, b] = ranks_of(lg[:, torch.as_tensor(UT)], np.array([UNIQ.index(t) if t in UNIQ else 0 for t in R["town"]]))
        f["top1"][:, b] = lg.argmax(-1).numpy(); f["kl"][:, b] = kl_final(final, lg)
    f["ctrl"] = ctrl; np.savez(os.path.join(L4, f"eval_{lens}_s{seed}_{step}.npz"), **f)
    # ---- TinyStories: every position ----
    items = [i for i in torch.load(os.path.join(IT, "magpie", "evalset.pt")) if i["kind"] == "tinystories"]
    ids = torch.tensor([i["ids"] for i in items])                     # [500, 128]
    nxt = ids[:, 1:].reshape(-1)                                      # next token of positions 0..126
    X = R["ts"][:, :127]                                              # [500, 127, 7, 384]
    X = X.reshape(-1, 7, 384); inp = ids[:, :127].reshape(-1); n = X.shape[0]; CH = 4096
    acc = {k: np.zeros(7) for k in ("kl", "ce", "in", "agree")}; pbar = torch.zeros(7, 8192, dtype=torch.float64)
    for i in range(0, n, CH):
        xs = X[i:i + CH]; fin = apply(xs[:, 6], 6); lpf = fin.log_softmax(-1); pf = lpf.exp(); fa = fin.argmax(-1)
        for b in range(7):
            lg = apply(xs[:, b], b); lp = lg.log_softmax(-1)
            acc["kl"][b] += float((pf * (lpf - lp)).sum(-1).sum()); acc["ce"][b] += float(-lp.gather(1, nxt[i:i + CH, None]).sum())
            acc["in"][b] += float((lg.argmax(-1) == inp[i:i + CH]).sum()); acc["agree"][b] += float((lg.argmax(-1) == fa).sum())
            pbar[b] += lp.exp().double().sum(0)
    pbar /= n; pbar_f = pbar[6]
    ts = dict(kl=(acc["kl"] / n).tolist(), ce=(acc["ce"] / n).tolist(), top1_is_input=(acc["in"] / n).tolist(),
              top1_agree=(acc["agree"] / n).tolist(), bias=[], over=[], n_positions=n)
    for b in range(7):
        ts["bias"].append(float((pbar_f * (pbar_f.log() - pbar[b].log())).sum()))
        top = torch.topk(pbar[b] - pbar_f, 5).indices
        ts["over"].append([[TOK.id_to_token(int(t)), round(float(pbar[b, t]), 4), round(float(pbar_f[t]), 4)] for t in top])
    out["ts"] = ts
    # ---- world summaries ----
    def summ(mask):
        m = np.asarray(mask)
        return dict(n=int(m.sum()),
                    med_rank_town=[float(np.median(f["rank_town"][m, b])) for b in range(7)],
                    med_rank_ctrl=[float(np.median(f["rank_ctrl"][m, b])) for b in range(7)],
                    ctrl_top10=[float((f["rank_ctrl"][m, b] <= 10).mean()) for b in range(7)],
                    town_first_of_towns=[float((f["trank"][m, b] == 1).mean()) for b in range(7)],
                    med_trank=[float(np.median(f["trank"][m, b])) for b in range(7)],
                    med_rank_country=[float(np.median(f["rank_country"][m, b])) for b in range(7)],
                    town_top1=[float((f["rank_town"][m, b] == 1).mean()) for b in range(7)],
                    town_top10=[float((f["rank_town"][m, b] <= 10).mean()) for b in range(7)],
                    country_top1=[float((f["rank_country"][m, b] == 1).mean()) for b in range(7)],
                    country_first_of8=[float((f["crank"][m, b] == 1).mean()) for b in range(7)],
                    kl=[float(f["kl"][m, b].mean()) for b in range(7)])
    kind = R["kind"]; th = R["two_hop"].astype(bool); rung = R["rung"]
    clean = np.isin(R["town"], UNIQ)               # town's first piece is its own (see UNIQ)
    out["uniq_towns"] = [TOWNS[j] for j in UNIQ]
    W_ = {}
    for nm, k in (("town", "town"), ("q", "two_hop")):
        base = kind == k
        W_[nm + "_all"] = summ(base)
        for half, hm in (("twohop", th), ("known", ~th)):
            W_[f"{nm}_{half}"] = summ(base & hm); W_[f"{nm}_{half}_clean"] = summ(base & hm & clean)
            W_[f"{nm}_{half}_clean_known"] = summ(base & hm & clean & (rung >= 100))
            for r in (1, 10, 100, 300, 1000):
                W_[f"{nm}_{half}_r{r}"] = summ(base & hm & (rung == r))
                W_[f"{nm}_{half}_clean_r{r}"] = summ(base & hm & clean & (rung == r))
    out["world"] = W_; out["n_clean_people"] = int(clean[kind == "town"].sum())
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"eval_{lens}_s{seed}_{step}.json"), "w"), indent=0)
print(lens, seed, step, "ts kl", [round(x, 2) for x in out["ts"]["kl"]], "ce", [round(x, 2) for x in out["ts"]["ce"]])
