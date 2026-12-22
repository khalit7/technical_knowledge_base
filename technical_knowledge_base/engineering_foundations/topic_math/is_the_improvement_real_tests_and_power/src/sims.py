#!/usr/bin/env python3
"""Simulations behind the Advanced tab and the Power lab (from lesson 16's page, unchanged). Writes inputs/sims_<part>.json (seeded, reproducible).

Run from src/ (as run for the page: numpy 2.5.3, scipy 1.18.1):
  python sims.py [part ...]
Parts: grid peek (default: both). Each part rewrites only its own key.
"""
import json, math, os, sys, time
import numpy as np
from scipy import stats

IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
parts = sys.argv[1:] or ["grid", "peek"]

# ---------------- the tiny model (root page): loss of a sampled next word ----------------
z = np.array([2.0, 1.0, 0.0]); P = np.exp(z) / np.exp(z).sum()
LOSS = -np.log(P)  # 0.408, 1.408, 2.408 nats

# ---------------- populations: name -> (sampler(rng, shape), mean, sd) ----------------
def pareto(a):
    # classical Pareto with x_m = 1: X = U^(-1/a)
    return lambda r, s: r.random(s) ** (-1.0 / a)
DIST = {
    "normal": (lambda r, s: r.standard_normal(s), 0.0, 1.0),
    "tiny": (lambda r, s: LOSS[r.choice(3, size=s, p=P)], float((P * LOSS).sum()),
             float(math.sqrt((P * LOSS ** 2).sum() - (P * LOSS).sum() ** 2))),
    "exponential": (lambda r, s: r.exponential(1.0, s), 1.0, 1.0),
    "lognormal": (lambda r, s: r.lognormal(0.0, 1.0, s), math.exp(0.5), math.sqrt((math.e - 1) * math.e)),
    "t3": (lambda r, s: r.standard_t(3, s), 0.0, math.sqrt(3.0)),
    "pareto25": (pareto(2.5), 2.5 / 1.5, math.sqrt(2.5 / (1.5 ** 2 * 0.5))),
}

def put(k, v):
    # one file per part, so parts can run in parallel: inputs/sims_<part>.json
    json.dump(v, open(os.path.join(IN, "sims_" + k + ".json"), "w"), separators=(",", ":"))

def r4(a): return [round(float(x), 4) for x in a]

# ---------------- part grid: coverage and power of four 95% intervals ----------------
def intervals(x, rng, B):
    """x: (R, n). Returns dict method -> (lo, hi) arrays for z, t, percentile and BCa bootstrap."""
    R, n = x.shape
    m = x.mean(1); s = x.std(1, ddof=1); se = s / math.sqrt(n)
    zc = stats.norm.ppf(0.975); tc = stats.t.ppf(0.975, n - 1)
    out = {"z": (m - zc * se, m + zc * se), "t": (m - tc * se, m + tc * se)}
    plo = np.empty(R); phi = np.empty(R); blo = np.empty(R); bhi = np.empty(R)
    CH = max(1, int(2e7 // (B * n)))
    for a in range(0, R, CH):
        xb = x[a:a + CH]; k = xb.shape[0]
        idx = rng.integers(0, n, size=(k, B, n))
        bm = np.take_along_axis(xb[:, None, :].repeat(B, 1), idx, 2).mean(2)  # (k, B)
        bm.sort(1)
        plo[a:a + k] = np.quantile(bm, 0.025, axis=1); phi[a:a + k] = np.quantile(bm, 0.975, axis=1)
        th = m[a:a + k, None]
        frac = ((bm < th).sum(1) + 0.5 * (bm == th).sum(1)) / B
        frac = np.clip(frac, 0.5 / B, 1 - 0.5 / B)
        z0 = stats.norm.ppf(frac)
        jk = (n * m[a:a + k, None] - xb) / (n - 1)  # jackknife means, closed form for the mean
        d = jk.mean(1, keepdims=True) - jk
        den = 6.0 * (d ** 2).sum(1) ** 1.5
        acc = np.where(den > 0, (d ** 3).sum(1) / np.where(den > 0, den, 1), 0.0)
        for q, dst in ((0.025, blo), (0.975, bhi)):
            zq = stats.norm.ppf(q)
            al = stats.norm.cdf(z0 + (z0 + zq) / (1 - acc * (z0 + zq)))
            al = np.nan_to_num(al, nan=q)
            dst[a:a + k] = [np.quantile(bm[i], al[i]) for i in range(k)]
    out["pct"] = (plo, phi); out["bca"] = (blo, bhi)
    return out

H_GRID = [round(h, 2) for h in np.arange(-1.0, 1.0001, 0.1)]
if "grid" in parts:
    t0 = time.time(); R, B = 5000, 999
    rng = np.random.default_rng(20261005)
    g = {"R": R, "B": B, "n": [5, 10, 20, 30, 50, 100, 200], "h": H_GRID, "dists": {}}
    for name, (smp, mu, sd) in DIST.items():
        g["dists"][name] = {"mean": round(mu, 4), "sd": round(sd, 4), "by_n": {}}
        for n in g["n"]:
            x = smp(rng, (R, n))
            iv = intervals(x, rng, B)
            cell = {}
            for meth, (lo, hi) in iv.items():
                cov = float(((lo <= mu) & (mu <= hi)).mean())
                below = float((hi < mu).mean()); above = float((lo > mu).mean())
                # operating characteristic: fraction of intervals that contain mu + h*sd
                oc = [float(((lo <= mu + h * sd) & (mu + h * sd <= hi)).mean()) for h in H_GRID]
                cell[meth] = {"cov": round(cov, 4), "miss_lo": round(below, 4), "miss_hi": round(above, 4),
                              "width": round(float((hi - lo).mean()) / sd, 4), "oc": r4(oc)}
            g["dists"][name]["by_n"][str(n)] = cell
            print(name, n, {k: v["cov"] for k, v in cell.items()}, round(time.time() - t0, 1), flush=True)
    put("grid", g)

# ---------------- part peek: optional stopping (testing as the data arrive) ----------------
if "peek" in parts:
    rng = np.random.default_rng(1969); R, N = 200000, 100
    looks = {1: 100, 2: 50, 5: 20, 10: 10, 20: 5, 50: 2, 100: 1}
    hit = {k: np.zeros(R, bool) for k in looks}
    for a in range(0, R, 20000):
        S = np.cumsum(rng.standard_normal((20000, N)), 1)
        Z = np.abs(S) / np.sqrt(np.arange(1, N + 1))  # z statistic with known sigma = 1 after m observations
        for k, step in looks.items():
            at = np.arange(step, N + 1, step) - 1
            hit[k][a:a + 20000] = (Z[:, at] > 1.959964).any(1)
    pk = {"R": R, "N": N, "rate": {str(k): round(float(v.mean()), 4) for k, v in hit.items()}}
    put("peek", pk); print("peek", pk)
