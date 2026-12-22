"""A13: how often a naive 95% interval from 10-fold cross-validation covers the error it seems to report. Three fresh sets of 8,000 datasets
(sims.py's part cv is one set of 4,000, whose 85.8% was a low draw). Linear regression, 20 features, n = 100, noise variance 1.
   OMP_NUM_THREADS=2 ~/kb_data/math/venv/bin/python -B cv_coverage.py      (about a minute; writes out/cv.json)"""
import json, os
import numpy as np
n, d, K, beta, avg = 100, 20, 10, np.ones(20) * .5, 1 + 20 / 79     # avg: exact error over training sets for this design
out = []
for seed in (1, 2, 3):
    rng = np.random.default_rng(seed); est, own, se = [], [], []
    for _ in range(8000):
        X = rng.standard_normal((n, d)); y = X @ beta + rng.standard_normal(n); perm = rng.permutation(n); e = np.empty(n)
        for f in np.array_split(perm, K):
            tr = np.setdiff1d(perm, f); w = np.linalg.solve(X[tr].T @ X[tr], X[tr].T @ y[tr]); e[f] = (y[f] - X[f] @ w) ** 2
        w = np.linalg.solve(X.T @ X, X.T @ y); est.append(e.mean()); se.append(e.std(ddof=1) / n ** .5); own.append(1 + ((w - beta) ** 2).sum())
    est, own, se = map(np.array, (est, own, se))
    out.append({'seed': seed, 'covers_own_model': float((abs(est - own) <= 1.96 * se).mean()), 'covers_average': float((abs(est - avg) <= 1.96 * se).mean()), 'sd_of_estimate': float(est.std(ddof=1)), 'mean_naive_se': float(se.mean()), 'correlation': float(np.corrcoef(est, own)[0, 1])})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/cv.json'), 'w'), indent=1); print(json.dumps(out, indent=0))
