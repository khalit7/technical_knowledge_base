"""fit.py: every fitted number of lesson 4, from the sweep's run logs (CPU, a few seconds).

  <world venv python> fit.py            # reads out/sweep/*.json and the world's numbers.json, writes out/fit.json

1. IsoFLOP curves (Chinchilla's Approach 2): at each budget, a parabola of held-out loss in log10 N through the runs;
   its bottom is that budget's compute-optimal size N_opt and loss L_min; D_opt = C / (6 N_opt).
2. The frontier: least squares of log10 N_opt and log10 D_opt on log10 C: N_opt = k C^a, D_opt = C / (6 N_opt).
3. The scaling law (Chinchilla's Approach 3): L(N, D) = E + A / N^alpha + B / D^beta, fitted to every run by
   minimising the Huber loss (delta 1e-3) of log L_pred - log L with L-BFGS from a grid of starting points
   (Hoffmann et al. 2022, section 3.3 and appendix D.2), in float64. Its optimum: N_opt = G (C/6)^(beta/(alpha+beta)),
   G = (alpha A / (beta B))^(1/(alpha+beta)).
4. Checks: robin-base (the world's run, 8.0e16 FLOPs, outside the fitted budgets) predicted against its measured
   held-out loss; each budget left out of the fit in turn and predicted.
5. The same frontier with non-embedding parameters (Kaplan's convention), for the Kaplan aside.
6. Over-training on our fit: every (N, D) with robin-base's predicted loss; training compute 6ND and serving cost
   2N per token against the compute-optimal point; the size below which no D reaches it; Sardana et al.'s optimum
   (minimise 6 N D + 2 N D_inf at that loss) for several lifetimes of served tokens D_inf.
"""
import glob, json, math, os

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
torch.set_default_dtype(torch.float64)


def load_runs():
    runs = []
    for f in sorted(glob.glob(os.path.join(HERE, "out/sweep/*.json"))):
        r = json.load(open(f))
        runs.append({k: r[k] for k in ("name", "size", "params", "params_non_embedding", "budget_target", "steps",
                                        "tokens", "flops_6ND", "peak_lr", "warmup", "epochs", "train_s", "heldout_loss")})
    return runs


def parabola(xs, ys):
    c = np.polyfit(xs, ys, 2)
    xm = -c[1] / (2 * c[0])
    return c, xm, float(np.polyval(c, xm))


def huber(r, d=1e-3):
    a = r.abs()
    return torch.where(a <= d, 0.5 * r ** 2, d * (a - 0.5 * d))


def fit_law(N, D, L):
    """Two stages: (1) for every pair of exponents on a grid (alpha, beta from 0.05 to 1.5 in steps of 0.025), E, A
    and B enter linearly, so they are solved by least squares with E, A, B >= 0 (a few candidate active sets);
    (2) the 20 best pairs by the Huber objective start L-BFGS on the Huber loss of log L (Chinchilla's objective)."""
    Nn, Dn, Ln = (np.array(v, dtype=float) for v in (N, D, L))
    cands = []
    grid = np.arange(0.05, 1.5001, 0.025)
    for al in grid:
        x = Nn ** -al
        for be in grid:
            y = Dn ** -be
            best = None
            for cols in ((0, 1, 2), (1, 2), (0, 1), (0, 2)):
                M = np.stack([np.ones_like(x), x, y], 1)[:, cols]
                c, *_ = np.linalg.lstsq(M, Ln, rcond=None)
                if (c <= 0).any():
                    continue
                full = np.zeros(3); full[list(cols)] = c
                pred = full[0] + full[1] * x + full[2] * y
                r = np.log(pred) - np.log(Ln)
                h = np.where(np.abs(r) <= 1e-3, 0.5 * r ** 2, 1e-3 * (np.abs(r) - 0.5e-3)).sum()
                if best is None or h < best[0]:
                    best = (h, full)
            if best:
                cands.append((best[0], al, be, best[1]))
    cands.sort(key=lambda t: t[0])
    Nt, Dt, Lt = map(torch.tensor, (Nn, Dn, Ln))
    best = None
    for h0, al, be, (E, A, B) in cands[:20]:
        p = torch.tensor([math.log(max(A, 1e-12)), math.log(max(B, 1e-12)), math.log(max(E, 1e-6)), al, be], requires_grad=True)
        opt = torch.optim.LBFGS([p], lr=1, max_iter=2000, tolerance_grad=1e-14, tolerance_change=1e-16, line_search_fn="strong_wolfe")

        def obj():
            a, b, e, al_, be_ = p
            pred = torch.logsumexp(torch.stack([a - al_ * torch.log(Nt), b - be_ * torch.log(Dt), e.expand_as(Nt)]), 0)
            return huber(pred - torch.log(Lt)).sum()

        def closure():
            opt.zero_grad(); v = obj(); v.backward(); return v
        try:
            opt.step(closure)
        except Exception:
            continue
        with torch.no_grad():
            v = float(obj())
        if math.isfinite(v) and (best is None or v < best[0]):
            best = (v, p.detach().clone())
    a, b, e, al, be = best[1].tolist()
    return {"E": math.exp(e), "A": math.exp(a), "B": math.exp(b), "alpha": al, "beta": be, "huber": best[0]}


def law(p, N, D):
    return p["E"] + p["A"] / N ** p["alpha"] + p["B"] / D ** p["beta"]


def law_opt(p, C):
    al, be = p["alpha"], p["beta"]
    G = (al * p["A"] / (be * p["B"])) ** (1 / (al + be))
    N = G * (C / 6) ** (be / (al + be))
    return N, C / (6 * N)


def frontier(points):
    lc = np.log10([q["C"] for q in points]); ln = np.log10([q["N_opt"] for q in points])
    a, lk = np.polyfit(lc, ln, 1)
    return float(a), float(10 ** lk)


def main():
    runs = load_runs()
    nb = json.load(open(os.path.join(WORLD, "numbers.json")))
    rb = dict(nb["robin_base"]); rb["heldout_loss"] = rb["final_heldout_loss"]
    out = {"runs": runs, "about": "written by fit.py from out/sweep/*.json; do not edit"}
    budgets = sorted({r["budget_target"] for r in runs})
    iso, iso_ne = [], []
    for c in budgets:
        rs = sorted([r for r in runs if r["budget_target"] == c], key=lambda r: r["params"])
        for key, store in (("params", iso), ("params_non_embedding", iso_ne)):
            xs = [math.log10(r[key]) for r in rs]; ys = [r["heldout_loss"] for r in rs]
            if len(rs) < 3:
                continue
            co, xm, lm = parabola(xs, ys)
            store.append({"C": c, "coef": [float(v) for v in co], "N_opt": 10 ** xm, "L_min": lm, "D_opt": c / (6 * 10 ** xm),
                          "tokens_per_param": c / (6 * 10 ** xm) / 10 ** xm, "sizes": [r["size"] for r in rs],
                          "best_run": min(rs, key=lambda r: r["heldout_loss"])["name"]})
    out["isoflop"] = iso
    a, k = frontier(iso)
    out["frontier"] = {"a": a, "k": k, "b": 1 - a}
    a2, k2 = frontier(iso_ne)
    out["frontier_non_embedding"] = {"a": a2, "k": k2, "isoflop": iso_ne}
    N = [r["params"] for r in runs]; D = [r["tokens"] for r in runs]; L = [r["heldout_loss"] for r in runs]
    p = fit_law(N, D, L)
    out["law"] = p
    out["law"]["a_formula"] = p["beta"] / (p["alpha"] + p["beta"])
    out["law"]["residuals"] = {r["name"]: law(p, r["params"], r["tokens"]) - r["heldout_loss"] for r in runs}
    out["law"]["rms_residual"] = math.sqrt(sum(v * v for v in out["law"]["residuals"].values()) / len(runs))
    out["law"]["optimum_at_budgets"] = [{"C": c, "N": law_opt(p, c)[0], "D": law_opt(p, c)[1]} for c in budgets + [6 * rb["params"] * rb["tokens"]]]
    Nr, Dr = rb["params"], rb["tokens"]
    pred = law(p, Nr, Dr)
    out["robin_base"] = {"N": Nr, "D": Dr, "C": 6 * Nr * Dr, "measured": rb["heldout_loss"], "predicted": pred,
                         "terms": {"E": p["E"], "capacity": p["A"] / Nr ** p["alpha"], "data": p["B"] / Dr ** p["beta"]},
                         "frontier_N_opt": k * (6 * Nr * Dr) ** a, "law_N_opt": law_opt(p, 6 * Nr * Dr)[0]}
    # leave one budget out
    loo = []
    for c in budgets:
        keep = [r for r in runs if r["budget_target"] != c]
        q = fit_law([r["params"] for r in keep], [r["tokens"] for r in keep], [r["heldout_loss"] for r in keep])
        held = [r for r in runs if r["budget_target"] == c]
        loo.append({"left_out": c, "alpha": q["alpha"], "beta": q["beta"], "E": q["E"],
                    "max_abs_error": max(abs(law(q, r["params"], r["tokens"]) - r["heldout_loss"]) for r in held),
                    "robin_base_pred": law(q, Nr, Dr)})
    out["leave_one_budget_out"] = loo
    # over-training at robin-base's predicted loss
    ell = pred
    Nmin = (p["A"] / (ell - p["E"])) ** (1 / p["alpha"])
    Dof = lambda n: (p["B"] / (ell - p["E"] - p["A"] / n ** p["alpha"])) ** (1 / p["beta"])
    ns = np.logspace(math.log10(Nmin * 1.02), math.log10(Nmin * 200), 400)
    curve = [(float(n), float(Dof(n))) for n in ns]
    i0 = min(range(len(curve)), key=lambda i: curve[i][0] * curve[i][1])
    n0, d0 = curve[i0]
    # refine the compute-optimal point on the iso-loss curve by ternary search in log N
    lo, hi = math.log10(Nmin * 1.0001), math.log10(Nmin * 1e4)
    f = lambda x: 10 ** x * Dof(10 ** x)
    for _ in range(200):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if f(m1) < f(m2): hi = m2
        else: lo = m1
    n0 = 10 ** ((lo + hi) / 2); d0 = Dof(n0)
    ot = {"loss": ell, "N_min": Nmin, "opt": {"N": n0, "D": d0, "C": 6 * n0 * d0}, "curve": [], "sizes": [], "sardana": []}
    for n, d in curve[::2]:
        ot["curve"].append({"N": n, "D": d, "train_x": n * d / (n0 * d0), "serve_x": n / n0, "tpp": d / n})
    sizes = {s: v["params"] for s, v in nb["ladder"].items() if isinstance(v, dict) and "params" in v}
    for s, n in sizes.items():
        if n > Nmin:
            d = Dof(n)
            ot["sizes"].append({"size": s, "N": n, "D": d, "tpp": d / n, "train_x": n * d / (n0 * d0), "serve_x": n / n0,
                                "breakeven_tokens": (6 * n * d - 6 * n0 * d0) / (2 * (n0 - n)) if n < n0 else None})
    for dinf in [0, 1e8, 1e9, 1e10, 1e11, 1e12]:
        g = lambda x: 6 * 10 ** x * Dof(10 ** x) + 2 * 10 ** x * dinf
        lo, hi = math.log10(Nmin * 1.0001), math.log10(Nmin * 1e4)
        for _ in range(200):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if g(m1) < g(m2): hi = m2
            else: lo = m1
        nb_ = 10 ** ((lo + hi) / 2); db = Dof(nb_)
        base = 6 * n0 * d0 + 2 * n0 * dinf
        ot["sardana"].append({"D_inf": dinf, "N": nb_, "D": db, "tpp": db / nb_, "total": g((lo + hi) / 2),
                              "total_at_opt": base, "saving": 1 - g((lo + hi) / 2) / base,
                              "inference_share_at_opt": 2 * n0 * dinf / base})
    out["overtrain"] = ot
    json.dump(out, open(os.path.join(HERE, "out/fit.json"), "w"), indent=1)
    print("isoflop", [(f"{q['C']:.0e}", round(q["N_opt"] / 1e6, 2), round(q["L_min"], 4), round(q["tokens_per_param"], 1)) for q in iso])
    print("frontier a", round(a, 3), "non-emb a", round(a2, 3))
    print("law", {k_: round(v, 4) for k_, v in p.items() if isinstance(v, float)}, "a_formula", round(out["law"]["a_formula"], 3),
          "rms", round(out["law"]["rms_residual"], 4))
    print("robin-base predicted", round(pred, 4), "measured", rb["heldout_loss"], "N_opt frontier", round(k * (6 * Nr * Dr) ** a / 1e6, 2), "M")
    print("loo", [(f"{q['left_out']:.0e}", round(q["max_abs_error"], 4), round(q["robin_base_pred"], 4)) for q in loo])
    print("overtrain", {"Nmin": round(Nmin / 1e6, 2), "opt": (round(n0 / 1e6, 2), round(d0 / 1e6, 1))})
    for s in ot["sizes"]:
        print("  ", s["size"], round(s["D"] / 1e6, 1), "M tok", round(s["tpp"], 1), "tpp", round(s["train_x"], 2), "x train", round(s["serve_x"], 2), "x serve")


if __name__ == "__main__":
    main()
