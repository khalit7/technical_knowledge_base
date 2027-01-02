"""reason1.py <seed> <step>: section 5's reason-1 test. Does a lens fitted to the answer slot itself read the country before block 5?
Start from the general tuned lens (tuned_s<seed>_<step>.pt) and fit it further on magpie's own output at the last position of the
country question ("Q: Which country does X live in? A:"), 5 folds split by person: fit on 4/5 of the 600 people (both halves; the target
is magpie's output distribution there, never the true country), test on the held-out fifth. Score: the country piece (the person's
country's first piece ranks first among the 8 countries' first pieces), on the known half, rungs 100 to 1,000 (180 people), per reading; and the same on the two-hop half (180); and the two-hop TOWN: the person's town's first piece first among the
first pieces of the 8 towns whose first piece is their own (the 40 two-hop people on rungs 100 to 1,000 living there).
Indices 0..5 are readings 0..5, so index b is 'after block b' (index 0 = before block 1).
Adam lr 1e-3, 300 full-batch steps, plus a penalty 1e-2 x squared distance from the general lens (so it adapts, not rebuilds).
Writes src/l4/out/reason1_s<seed>_<step>[_f<FOLD_SEED>].json. CPU, or a GPU with DEV=cuda."""
import os, sys, json, copy, numpy as np, torch
from lens_lib import *
torch.set_num_threads(8); torch.manual_seed(0)
s, st = int(sys.argv[1]), int(sys.argv[2])
DEV = os.environ.get("DEV", "cpu")   # the same computation on a GPU when one is free
R = load_reads(s, st); H = Head(s, st).to(DEV)
T0 = Tuned(); T0.load_state_dict(torch.load(os.path.join(L4, f"tuned_s{s}_{st}.pt"), map_location="cpu")["state"]); T0 = T0.to(DEV)
X = torch.as_tensor(R["world"][600:1200]).float().to(DEV)                           # [600, 7, 384]
with torch.no_grad(): lpf = H(X[:, 6]).log_softmax(-1); pf = lpf.exp()
CT = torch.as_tensor(COUNTRY_T).to(DEV)
from collections import Counter   # the town piece, as in lens_eval.py: towns whose first piece no other town or country shares
cnt = Counter(TOWN_T.tolist()); UNIQ = [j for j in range(48) if cnt[TOWN_T[j]] == 1 and TOWN_T[j] not in set(COUNTRY_T.tolist())]
UT = torch.as_tensor(TOWN_T[UNIQ]).to(DEV); town = np.array(R["town"][600:1200]); clean = np.isin(town, UNIQ)
tpos = np.array([UNIQ.index(t) if t in UNIQ else -1 for t in town])
country = np.array(R["country"][600:1200]); th = np.array(R["two_hop"][600:1200]).astype(bool); rung = np.array(R["rung"][600:1200])
test_set = (~th) & np.isin(rung, (100, 300, 1000))
FS = int(os.environ.get("FOLD_SEED", "0"))   # 1 = a fresh split of the people into five folds (the "at the edge" rerun)
folds = np.random.default_rng(FS).permutation(600) % 5
hit = np.zeros((600, 6)); hit0 = np.zeros((600, 6)); thit = np.zeros((600, 6)); thit0 = np.zeros((600, 6))
for k in range(5):
    tr, te = np.where(folds != k)[0], np.where(folds == k)[0]; trT, teT = torch.as_tensor(tr, device=DEV), torch.as_tensor(te, device=DEV)
    T = copy.deepcopy(T0); ref = [p.detach().clone() for p in T.parameters()]
    opt = torch.optim.Adam(T.parameters(), lr=1e-3)
    for it in range(300):
        loss = 0
        for b in range(6):
            lp = H(T(X[trT, b], b)).log_softmax(-1); loss = loss + (pf[trT] * (lpf[trT] - lp)).sum(-1).mean()
        loss = loss + 1e-2 * sum(((p - r) ** 2).sum() for p, r in zip(T.parameters(), ref))
        opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        for b in range(6):
            for TT, Hh in ((T, hit), (T0, hit0)):
                lo = H(TT(X[teT, b], b)); Hh[te, b] = (lo[:, CT].argmax(1).cpu().numpy() == country[te])
                (thit if TT is T else thit0)[te, b] = (lo[:, UT].argmax(1).cpu().numpy() == tpos[te])
    print("fold", k, "done", round(float(loss.detach()), 3), flush=True)
th_set = th & np.isin(rung, (100, 300, 1000))
out = dict(seed=s, step=st, n=int(test_set.sum()), slot_lens=[round(float(hit[test_set, b].mean()), 4) for b in range(6)],
           general_lens=[round(float(hit0[test_set, b].mean()), 4) for b in range(6)],
           n_twohop=int(th_set.sum()), slot_lens_twohop=[round(float(hit[th_set, b].mean()), 4) for b in range(6)],
           general_lens_twohop=[round(float(hit0[th_set, b].mean()), 4) for b in range(6)],
           n_town_twohop=int((th_set & clean).sum()), town_slot_twohop=[round(float(thit[th_set & clean, b].mean()), 4) for b in range(6)],
           town_general_twohop=[round(float(thit0[th_set & clean, b].mean()), 4) for b in range(6)])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"reason1_s{s}_{st}" + (f"_f{FS}" if FS else "") + ".json"), "w")); print(out)
