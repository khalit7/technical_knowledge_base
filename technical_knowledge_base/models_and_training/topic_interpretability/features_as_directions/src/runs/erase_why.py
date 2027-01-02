"""erase_why.py: after LEACE, where does magpie still find the country? (cold reads v3, item 2). Same people, folds and
LEACE as erase_heldout.py, after blocks 5 and 6, held out. Variants, each the share of the 180 people answered right:
- whole: whole-name log-probability, erased at every position (the page's number; must reproduce erase_heldout);
- first: the first piece only (the 8 countries' first pieces differ), erased at every position;
- ans_only: whole name, erased only at the answer position (the ":" of "A:"), not at the country's later tokens;
- first_ans_only: first piece, erased only at the answer position (after block 5 block 6 still reads earlier positions);
- none_first: nothing erased, first piece only;
- insample: LEACE fit on all 180 people and scored on the same people (whole name, every position).
Usage: python erase_why.py <checkpoint.pt> <answer.npz> <out.json>"""
import json, sys
import numpy as np, torch
import acts as A
from probe_lib import group_folds
import model as M
from erase_heldout import leace, SEL, c


def scores(m, people, k, Mt, mu, first=False, ans_only=False):
    pre = [A.enc(A.Q_COUNTRY.format(p=p["name"])) for p in people]
    ct = [A.TOK.encode(" " + x).ids for x in A.COUNTRIES]
    rows, idx = [], []
    for i, s in enumerate(pre):
        for j, t in enumerate(ct): rows.append(s + t); idx.append((i, j, len(s), len(t)))
    L = max(len(r) for r in rows); out = np.zeros((len(people), len(ct)))
    Mt, mu = Mt.to(A.DEV), mu.to(A.DEV); hold = {}
    def f(x, hook):
        e = (x - mu) @ Mt
        return x - (e * hold["pm"][..., None] if ans_only else e)
    for s0 in range(0, len(rows), 1024):
        ch = rows[s0:s0 + 1024]; ix = idx[s0:s0 + 1024]
        toks = torch.zeros(len(ch), L, dtype=torch.long); mask = torch.zeros(len(ch), L - 1, dtype=torch.bool); pm = torch.zeros(len(ch), L)
        for i, (r, (_, _, a, n)) in enumerate(zip(ch, ix)):
            toks[i, :len(r)] = torch.tensor(r); mask[i, a - 1:a - 1 + (1 if first else n)] = True; pm[i, a - 1] = 1
        hold["pm"] = pm.to(A.DEV)
        with torch.no_grad():
            toks, mask = toks.to(A.DEV), mask.to(A.DEV)
            lg = m.run_with_hooks(toks, fwd_hooks=[(f"blocks.{k - 1}.hook_resid_post", f)])
            lp = lg[:, :-1].float().log_softmax(-1).gather(-1, toks[:, 1:, None])[..., 0]
            s = (lp * mask).sum(1).double().cpu().numpy()
        for i, (pi, cj, _, _) in enumerate(ix): out[pi, cj] = s[i]
    return out.argmax(1)


if __name__ == "__main__":
    ck, src, dst = sys.argv[1:4]
    m = M.load(ck, A.DEV); Xq = np.load(src)["Xq"]; y = c[SEL]; n = len(SEL)
    folds = list(group_folds(np.arange(n), 5)); out = {}
    for k in (5, 6):
        X = Xq[SEL, k]; R = {v: np.zeros(n, bool) for v in ("whole", "first", "ans_only", "first_ans_only", "none_first")}
        for tr, te in folds:
            ppl = [A.PEOPLE[i] for i in SEL[te]]; Lr, muL = leace(X[tr], y[tr])
            R["whole"][te] = scores(m, ppl, k, Lr, muL) == y[te]
            R["first"][te] = scores(m, ppl, k, Lr, muL, first=True) == y[te]
            R["ans_only"][te] = scores(m, ppl, k, Lr, muL, ans_only=True) == y[te]
            R["first_ans_only"][te] = scores(m, ppl, k, Lr, muL, first=True, ans_only=True) == y[te]
            R["none_first"][te] = scores(m, ppl, k, torch.zeros_like(Lr), muL, first=True) == y[te]
        La, muA = leace(X, y); ppl = [A.PEOPLE[i] for i in SEL]
        out[k] = {v: float(r.mean()) for v, r in R.items()}
        out[k]["insample"] = float((scores(m, ppl, k, La, muA) == y).mean())
        print(k, json.dumps(out[k]), flush=True)
    json.dump(out, open(dst, "w"), indent=1)
