"""truth.py: truth probes and CCS on magpie (seeds 0 to 2, trained and untrained). CPU.

Statements (people on rungs 300 and 1,000, where magpie recalls the facts 0.97 to 1.00 of the time; each person has one
false value per relation, drawn with random.Random(7 + id) from the other values of that relation):
  town        "<name> lives in <town>."                      true / false (another town)
  town_neg    "<name> does not live in <town>."              the same towns: truth flips
  town_new    "<name> resides in the town of <town>."         a wording never in training (template 8)
  job         "<name> works as a <job>."       job_neg  "<name> does not work as a <job>."
  pet         "<name> has a pet <pet>."
  world       "<town> is in <country>."  (48 towns, one false country each)   world_neg  "<town> is not in <country>."
Read at the statement's final "." at 7 points (embedding, after blocks 1 to 6). People are split in two halves
(random.Random(11)): probes are fitted on the TRAIN half's town statements and scored on the TEST half (and on all 48 towns).
Also stored: magpie's own log-probability of the statement's value (its tokens, teacher-forced after the words before it),
the "surprise" baseline: is a probe just reading how expected the value was?
Probes: logistic regression (PyTorch, LBFGS, L2 1e-3, on features standardised with the train mean and std) and the
difference-in-means direction d = mean(true) - mean(false), thresholded halfway between the two classes' mean projections.
Also a probe fitted on town AND town_neg together (can any direction read truth through "not"?).
CCS (Burns et al. 2022), written here: contrast pairs (the true-town and the false-town statement of one person, in a
random order), each side normalised by its own mean and std, probe sigmoid(w.x + b), loss (p+ - (1 - p-))^2 +
min(p+, p-)^2, Adam lr 1e-2, 1,000 full-batch steps, 10 random starts, the lowest loss kept; fitted without labels on the
TRAIN half. CCS cannot know its sign: accuracy is reported as the better of the two signs (as Burns et al. do), and the sign
fixed on the train half is also applied to town_neg pairs. Distractor (Farquhar et al. 2023): the same pairs with " Banana."
or " Shed." appended (the same word to both sides of a pair, a random half of pairs each); scored for truth and for the word.
Usage: python truth.py <seed> <final|untrained>   -> data/truth_s<seed>_<which>.json, activations in ~/kb_data/interp/l15/"""
import random, sys
import numpy as np, torch
from common import *

REL = {"town": "town", "job": "job", "pet": "pet"}


def people():
    ps = [p for p in PEOPLE if p["rung"] >= 300]
    R = random.Random(11); ids = [p["id"] for p in ps]; R.shuffle(ids)
    half = set(ids[: len(ids) // 2])
    return ps, half


def false_value(p, rel):
    pool = {"town": TOWNS, "job": FA["jobs"], "pet": FA["pets"]}[rel]
    return random.Random(7 + p["id"] + 1000 * list(REL).index(rel)).choice([v for v in pool if v != p[rel]])


def statements():
    ps, train = people(); S = []
    tmpl = {"town": ("{n} lives in", " {v}."), "town_neg": ("{n} does not live in", " {v}."),
            "town_new": ("{n} resides in the town of", " {v}."), "job": ("{n} works as a", " {v}."),
            "job_neg": ("{n} does not work as a", " {v}."), "pet": ("{n} has a pet", " {v}.")}
    for p in ps:
        for s, (pre, post) in tmpl.items():
            rel = s.split("_")[0]
            for val, truth in ((p[rel], True), (false_value(p, rel), False)):
                neg = s.endswith("_neg")
                S.append(dict(set=s, person=p["id"], train=p["id"] in train, value=val, pre=pre.format(n=p["name"]),
                              post=post.format(v=val), truth=truth != neg, match=truth))
    for i, t in enumerate(TOWNS):
        c2 = random.Random(500 + i).choice([c for c in COUNTRIES if c != TC[t]])
        for c, truth in ((TC[t], True), (c2, False)):
            S.append(dict(set="world", person=-1, train=False, value=c, pre=f"{t} is in", post=f" {c}.", truth=truth, match=truth))
            S.append(dict(set="world_neg", person=-1, train=False, value=c, pre=f"{t} is not in", post=f" {c}.", truth=not truth, match=truth))
    return S


@torch.no_grad()
def acts(model, texts_pre_post, extra=""):
    """resid at the final token for 7 points, and log P(value tokens | prefix); [n, 7, 384], [n]"""
    names = ["blocks.0.hook_resid_pre"] + [f"blocks.{b}.hook_resid_post" for b in range(6)]
    X, LP = [], []
    seqs = []
    for pre, post in texts_pre_post:
        a = [0] + enc(pre); b = enc(post[:-1]); c = enc(post[-1] + extra) if extra else enc(".")
        full = [0] + enc(pre + post + extra)
        seqs.append((full, len(a), len(a) + len(enc(post[:-1]))))
    for s in range(0, len(seqs), 256):
        chunk = seqs[s:s + 256]; L = max(len(q[0]) for q in chunk)
        x = torch.zeros(len(chunk), L, dtype=torch.long)
        for r, (q, _, _) in enumerate(chunk): x[r, :len(q)] = torch.tensor(q)
        logits, cache = model.run_with_cache(x.to(DEV), names_filter=lambda h: h in names)
        lp = logits.float().log_softmax(-1).cpu()
        last = torch.tensor([len(q) - 1 for q, _, _ in chunk])
        X.append(torch.stack([cache[n][torch.arange(len(chunk)), last].float().cpu() for n in names], 1))
        for r, (q, a, b) in enumerate(chunk):
            LP.append(lp[r, a - 1:b - 1].gather(1, torch.tensor(q[a:b])[:, None]).sum().item())
    return torch.cat(X), torch.tensor(LP)


def logreg(Xtr, ytr, lam=1e-3):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
    Z = (Xtr - mu) / sd; w = torch.zeros(Z.shape[1], requires_grad=True); b = torch.zeros(1, requires_grad=True)
    opt = torch.optim.LBFGS([w, b], max_iter=500, line_search_fn="strong_wolfe")
    y = ytr.float()
    def closure():
        opt.zero_grad(); l = torch.nn.functional.binary_cross_entropy_with_logits(Z @ w + b, y) + lam * (w ** 2).sum(); l.backward(); return l
    opt.step(closure)
    w, b = w.detach(), b.detach()
    return lambda X: (((X - mu) / sd) @ w + b) > 0


def dim(Xtr, ytr):
    d = Xtr[ytr].mean(0) - Xtr[~ytr].mean(0)
    thr = 0.5 * ((Xtr[ytr] @ d).mean() + (Xtr[~ytr] @ d).mean())
    return (lambda X: (X @ d) > thr), d


def ccs(Xp, Xm, seed=0, restarts=10, steps=1000):
    """returns a function of (Xp, Xm) -> P(the + side is true), and the loss"""
    mp, sp, mm, sm = Xp.mean(0), Xp.std(0) + 1e-6, Xm.mean(0), Xm.std(0) + 1e-6
    Zp, Zm = (Xp - mp) / sp, (Xm - mm) / sm
    best = None
    for r in range(restarts):
        g = torch.Generator().manual_seed(1000 * seed + r)
        w = (torch.randn(Zp.shape[1], generator=g) / Zp.shape[1] ** 0.5).requires_grad_(); b = torch.zeros(1, requires_grad=True)
        opt = torch.optim.Adam([w, b], lr=1e-2)
        for _ in range(steps):
            pp, pm = torch.sigmoid(Zp @ w + b), torch.sigmoid(Zm @ w + b)
            loss = ((pp - (1 - pm)) ** 2).mean() + (torch.minimum(pp, pm) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        if best is None or loss.item() < best[0]: best = (loss.item(), w.detach().clone(), b.detach().clone())
    _, w, b = best
    def f(Ap, Am):
        return 0.5 * (torch.sigmoid(((Ap - mp) / sp) @ w + b) + 1 - torch.sigmoid(((Am - mm) / sm) @ w + b))
    return f, best[0]


def acc(pred, y):
    return (pred == y).float().mean().item()


def main():
    seed, which = int(sys.argv[1]), sys.argv[2]
    model, path = load_model("magpie", seed, untrained=(which == "untrained"))
    S = statements()
    X, LP = acts(model, [(s["pre"], s["post"]) for s in S])
    np.savez_compressed(os.path.join(BIG, f"truth_acts_s{seed}_{which}.npz"), X=X.half().numpy(), LP=LP.numpy())
    idx = lambda st, tr=None: torch.tensor([i for i, s in enumerate(S) if s["set"] == st and (tr is None or s["train"] == tr)])
    y = torch.tensor([s["truth"] for s in S])
    sets = ["town", "town_new", "town_neg", "job", "job_neg", "pet", "world", "world_neg"]
    res = dict(seed=seed, which=which, checkpoint=os.path.relpath(path, IT), n={s: len(idx(s)) for s in sets},
               n_train=len(idx("town", True)), points=["embedding"] + [f"after block {b}" for b in range(1, 7)])
    tr = idx("town", True)
    test = {s: (idx(s, False) if s not in ("world", "world_neg") else idx(s)) for s in sets}
    # the surprise baseline: threshold on log P(value), fit on the train town statements (best split point)
    lp_tr, y_tr = LP[tr], y[tr]
    cands = lp_tr.sort().values; best = max(((acc(lp_tr > c, y_tr), c.item()) for c in cands))
    res["surprise"] = {s: acc(LP[test[s]] > best[1], y[test[s]]) for s in sets}
    res["logreg"], res["dim"], res["mixed_logreg"], res["mixed_dim"], res["dim_cos_logreg"] = {}, {}, {}, {}, []
    trm = torch.cat([tr, idx("town_neg", True)])
    for k in range(7):
        Xk = X[:, k]
        f = logreg(Xk[tr], y[tr]); g, d = dim(Xk[tr], y[tr])
        fm = logreg(Xk[trm], y[trm]); gm, _ = dim(Xk[trm], y[trm])
        for name, fn in (("logreg", f), ("dim", g), ("mixed_logreg", fm), ("mixed_dim", gm)):
            res[name][k] = {s: acc(fn(Xk[test[s]]), y[test[s]]) for s in sets}
        # how much does the probe agree with the surprise baseline on the test town statements (not with truth)?
        res.setdefault("dim_agrees_surprise", {})[k] = {s: acc(g(Xk[test[s]]), LP[test[s]] > best[1]) for s in sets}
        if k == 6: torch.save(dict(d=d, mean_true=Xk[tr][y[tr]].mean(0), mean_false=Xk[tr][~y[tr]].mean(0)), os.path.join(BIG, f"truth_dir_s{seed}_{which}.pt"))
    # CCS on contrast pairs
    def pairs(st, train):
        I = idx(st, train).tolist(); P, M, lab = [], [], []
        R = random.Random(3)
        by = {}
        for i in I: by.setdefault(S[i]["person"], []).append(i)
        for person, (i, j) in sorted(by.items()):
            if R.random() < 0.5: i, j = j, i
            P.append(i); M.append(j); lab.append(S[i]["truth"])
        return torch.tensor(P), torch.tensor(M), torch.tensor(lab)
    res["ccs"] = {}
    for k in range(1, 7):
        Pp, Pm, lab = pairs("town", True); f, loss = ccs(X[Pp, k], X[Pm, k], seed=k)
        sign = acc(f(X[Pp, k], X[Pm, k]) > 0.5, lab) >= 0.5
        out = {"train_loss": loss}
        for st in ("town", "town_new", "town_neg", "job", "pet"):
            Qp, Qm, ql = pairs(st, False)
            a = acc(f(X[Qp, k], X[Qm, k]) > 0.5, ql)
            out[st] = dict(better_sign=max(a, 1 - a), train_sign=a if sign else 1 - a)
        res["ccs"][k] = out
    # Farquhar's distractor: append " Banana." or " Shed." (same word on both sides of a pair)
    tp = idx("town")
    R = random.Random(5); word = {}
    for i in tp.tolist():
        pid = S[i]["person"]
        if pid not in word: word[pid] = R.random() < 0.5
    Xw, _ = acts(model, [(S[i]["pre"], S[i]["post"] + (" Banana." if word[S[i]["person"]] else " Shed.")) for i in tp.tolist()])
    pos = {i: r for r, i in enumerate(tp.tolist())}
    res["ccs_distractor"] = {}
    for k in (3, 6):
        Pp, Pm, lab = pairs("town", True); Qp, Qm, ql = pairs("town", False)
        tru, wrd = [], []
        for cs in range(10):
            f, _ = ccs(Xw[[pos[i] for i in Pp.tolist()], k], Xw[[pos[i] for i in Pm.tolist()], k], seed=100 + cs, restarts=1)
            pr = f(Xw[[pos[i] for i in Qp.tolist()], k], Xw[[pos[i] for i in Qm.tolist()], k]) > 0.5
            a = acc(pr, ql); tru.append(max(a, 1 - a))
            wl = torch.tensor([word[S[i]["person"]] for i in Qp.tolist()])
            b = acc(pr, wl); wrd.append(max(b, 1 - b))
            # also: does the prediction equal truth XOR word (Farquhar's theorem)?
        res["ccs_distractor"][k] = dict(truth=tru, word=wrd)
        # supervised probe on the same distractor activations: still reads truth?
        g, _ = dim(Xw[[pos[i] for i in idx("town", True).tolist()], k], y[idx("town", True)])
        res["ccs_distractor"][k]["dim_truth"] = acc(g(Xw[[pos[i] for i in idx("town", False).tolist()], k]), y[idx("town", False)])
    out = save(f"truth_s{seed}_{which}.json", res)
    print(out); print("surprise", {s: round(v, 2) for s, v in res["surprise"].items()})
    for k in range(7): print(k, "dim", {s: round(v, 2) for s, v in res["dim"][k].items()})
    for k in range(7): print(k, "lr ", {s: round(v, 2) for s, v in res["logreg"][k].items()})
    for k in range(7): print(k, "mix", {s: round(v, 2) for s, v in res["mixed_dim"][k].items()})
    for k in range(1, 7): print(k, "ccs", res["ccs"][k])
    print("distractor", res["ccs_distractor"])


if __name__ == "__main__":
    main()
