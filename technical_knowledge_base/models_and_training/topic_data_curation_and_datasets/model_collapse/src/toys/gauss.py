"""The one-dimensional picture of model collapse (Shumailov et al.'s first example): a Gaussian refit on its own samples.
Generation 0's data: N = 100 draws from the real distribution, a standard normal (mean 0, sd 1). A "model" is a normal
distribution with the mean and standard deviation of its training data (maximum likelihood: divide by N). Generation k
draws N samples from model k-1 and fits model k. Workflows, as for the language models:
  replace     fit on the N new samples only
  accumulate  fit on the real N plus every generation's samples so far (k+1) x N points
  subsample   the same growing pool, but fit on N points drawn from it without replacement (fixed compute)
  unbiased    replace, with the standard deviation divided by N - 1 instead of N (an unbiased variance)
For each model: sd, mean, and its tail mass: the probability it gives to |x| > 2 and to |x| > 3 (real: 4.55% and 0.27%).
2,000 independent chains (seed 15), 200 generations; we keep the 10th, 50th and 90th percentile over chains per generation,
the share of chains whose sd fell below 0.5, and one chain's models (chain 0 of the batch, kept for reference).
usage: python3 -I gauss.py > ../data/gauss.json"""
import json, sys, math
import numpy as np
from math import erfc, sqrt

N, G, C = 100, 200, 2000
tail = lambda mu, sd, a: 0.5 * erfc((a - mu) / (sd * sqrt(2))) + 0.5 * erfc((a + mu) / (sd * sqrt(2)))


def run(mode, seed=15):
    rng = np.random.default_rng(seed)
    real = rng.standard_normal((C, N))
    pool = [real]
    x = real
    ddof = 1 if mode == "unbiased" else 0
    mu, sd = x.mean(1), x.std(1, ddof=ddof)
    hist = [(mu, sd)]
    for g in range(1, G + 1):
        new = mu[:, None] + sd[:, None] * rng.standard_normal((C, N))
        if mode in ("replace", "unbiased"): fit = new
        else:
            pool.append(new)
            allp = np.concatenate(pool, 1)
            if mode == "accumulate": fit = allp
            else:
                idx = np.argsort(rng.random(allp.shape), 1)[:, :N]; fit = np.take_along_axis(allp, idx, 1)
        mu, sd = fit.mean(1), fit.std(1, ddof=ddof)
        hist.append((mu, sd))
    out = []
    for g, (mu, sd) in enumerate(hist):
        t2 = np.array([tail(m, s, 2) for m, s in zip(mu, sd)]); t3 = np.array([tail(m, s, 3) for m, s in zip(mu, sd)])
        q = lambda a: [round(float(v), 5) for v in np.percentile(a, [10, 50, 90])]
        out.append(dict(g=g, sd=q(sd), mean=q(mu), absmean=q(np.abs(mu)), tail2=q(t2), tail3=q(t3),
                        below_half=round(float((sd < 0.5).mean()), 4), mean_var=round(float((sd ** 2).mean()), 5), chain0=[round(float(mu[0]), 5), round(float(sd[0]), 5)]))
    return out


def one_chain():
    """The page's printed code, exactly: one chain, its (mean, sd) at every generation."""
    rng = np.random.default_rng(15)
    x = rng.standard_normal(100)                 # generation 0's real data
    mu, sd = x.mean(), x.std()                   # fit: mean, sd dividing by N
    out = [(mu, sd)]
    for k in range(1, 201):
        x = mu + sd * rng.standard_normal(100)   # the model writes 100 points
        mu, sd = x.mean(), x.std()               # the next generation fits only them
        out.append((mu, sd))
    return [[round(float(m), 5), round(float(s), 5)] for m, s in out]


if __name__ == "__main__":
    res = {m: run(m) for m in ("replace", "unbiased", "accumulate", "subsample")}
    json.dump(dict(params=dict(N=N, G=G, chains=C, seed=15), real_tail2=round(tail(0, 1, 2), 6), real_tail3=round(tail(0, 1, 3), 6),
                   runs=res, chain=one_chain()), sys.stdout, separators=(",", ":"))
