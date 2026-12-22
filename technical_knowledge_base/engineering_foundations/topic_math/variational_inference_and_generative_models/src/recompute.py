# The closed-form numbers of the Advanced tab, recomputed, with Monte Carlo checks. compute.py holds the numbers of the Reading tab.
# Run: python3 recompute.py   (NumPy only). Writes inputs/numbers.json; check_js.mjs compares the page's JavaScript with it.
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(2026)
N = {}
def r(v, k=4): return float(round(float(v), k))
LN2PI = math.log(2 * math.pi)
def lognorm(x, m, v): return -0.5 * (LN2PI + np.log(v)) - (x - m) ** 2 / (2 * v)

# ---------- 1. Change of variables (D2) ----------
N['flow'] = {'affine_px_at_3': r(math.exp(lognorm(1.0, 0, 1)) / 2), 'lognormal_px_at_2': r(math.exp(lognorm(math.log(2), 0, 1)) / 2),
             'logdet_affine': r(math.log(2))}
zz = rng.standard_normal(4_000_000); xs = np.exp(zz)
N['flow']['lognormal_mc_at_2'] = r(((xs > 1.99) & (xs < 2.01)).mean() / 0.02, 3)

# ---------- 2. Diffusion (D3 to D5): schedules, q(x_t | x_0) by Monte Carlo of the step-by-step chain ----------
T = 1000
bl = np.linspace(1e-4, 0.02, T); abl = np.cumprod(1 - bl)
tt = np.arange(T + 1); f = np.cos((tt / T + 0.008) / 1.008 * math.pi / 2) ** 2; abc_raw = f / f[0]
bc = np.clip(1 - abc_raw[1:] / abc_raw[:-1], 0, 0.999); abc = np.cumprod(1 - bc)
N['sched'] = {'lin': {str(t): r(abl[t - 1], 6) for t in [1, 10, 100, 200, 250, 500, 750, 1000]},
              'cos': {str(t): r(abc[t - 1], 6) for t in [1, 10, 100, 200, 250, 500, 750, 999, 1000]}}
N['sched']['lin_lambda'] = {str(t): r(math.log(abl[t - 1] / (1 - abl[t - 1])), 2) for t in [1, 200, 500, 1000]}
N['sched']['cos_lambda'] = {str(t): r(math.log(abc[t - 1] / (1 - abc[t - 1])), 2) for t in [1, 200, 500, 999, 1000]}
a200 = abl[199]
x0 = np.array([0.5, -0.2]); e = np.array([1.0, -0.5])
N['root'] = {'abar200': r(a200), 'sqrt': r(math.sqrt(a200)), 'sqrt1m': r(math.sqrt(1 - a200)), 'xt': [r(v) for v in math.sqrt(a200) * x0 + math.sqrt(1 - a200) * e]}
M = 200_000; xt = np.tile(x0, (M, 1)); mc = {}
for t in range(1, T + 1):
    xt = math.sqrt(1 - bl[t - 1]) * xt + math.sqrt(bl[t - 1]) * rng.standard_normal((M, 2))
    if t in (1, 200, 1000):
        mc[str(t)] = {'mean': [r(v) for v in xt.mean(0)], 'var': [r(v) for v in xt.var(0)],
                      'closed_mean': [r(v) for v in math.sqrt(abl[t - 1]) * x0], 'closed_var': r(1 - abl[t - 1])}
N['qxt_mc'] = mc
# posterior q(x_{t-1} | x_t, x_0) (Ho et al. Eq. 6-7) against Gaussian conditioning of the joint, 1-D, t = 200
t = 200; ap_, at_, be = abl[t - 2], abl[t - 1], bl[t - 1]
mu_coef0 = math.sqrt(ap_) * be / (1 - at_); mu_coefT = math.sqrt(1 - be) * (1 - ap_) / (1 - at_); btil = (1 - ap_) / (1 - at_) * be
# joint of (x_{t-1}, x_t) given x0: cov [[1-ap, sqrt(a_t)(1-ap)], [ ., 1-at]]
c12 = math.sqrt(1 - be) * (1 - ap_); cond_var = (1 - ap_) - c12 ** 2 / (1 - at_)
N['post'] = {'t': t, 'coef_x0': r(mu_coef0, 6), 'coef_xt': r(mu_coefT, 6), 'beta_tilde': r(btil, 8), 'beta': r(be, 8),
             'cond_coef_xt': r(c12 / (1 - at_), 6), 'cond_coef_x0': r(math.sqrt(ap_) - c12 * math.sqrt(at_) / (1 - at_), 6), 'cond_var': r(cond_var, 8)}
# the weight Ho et al. drop (Eq. 12 with sigma_t^2 = beta_t): beta_t / (2 alpha_t (1 - abar_t))
wts = {str(t): r(bl[t - 1] / (2 * (1 - bl[t - 1]) * (1 - abl[t - 1])), 4) for t in [1, 2, 10, 100, 200, 500, 1000]}
N['w12'] = wts
# Tweedie on Gaussian data: x0 ~ N(0, 1) -> x_t ~ N(0, 1); optimal eps = sqrt(1-abar) x_t; score = -x_t
zz0 = rng.standard_normal(1_000_000); ee = rng.standard_normal(1_000_000); xt1 = math.sqrt(a200) * zz0 + math.sqrt(1 - a200) * ee
bslope = float((xt1 * ee).mean() / (xt1 * xt1).mean())
N['tweedie'] = {'slope_mc': r(bslope), 'slope_closed': r(math.sqrt(1 - a200))}
json.dump(N, open(os.path.join(HERE, 'inputs', 'numbers.json'), 'w'), indent=1)
print(json.dumps(N, indent=1)[:6000])
