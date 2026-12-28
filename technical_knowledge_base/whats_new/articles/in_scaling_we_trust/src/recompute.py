"""Recompute every derived number the page quotes from inputs/figures.json; writes inputs/derived.json (shipped to the
page as window.ARTICLE.der by mk_article.py's DATA_EXTRA, and read by check_page.mjs).

  python3 recompute.py          (build.sh runs it before mk_article.py)

Rounding is half-up on exact decimals, so the output does not depend on the Python version.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, 'inputs', 'figures.json'), encoding='utf-8'))
r = lambda x, n=1: float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))
D = {}

# 1. Identifiability: at a fixed 20 tokens per parameter, swapping the exponents and rescaling A and B fits every run
#    identically, yet moves the compute-optimal token count (Part I, concrete example; Figure 4).
h = F['hoffmann']; E, A, B, a, b, k, C = h['E'], h['A'], h['B'], h['alpha'], h['beta'], h['tpp'], h['C']
A2, B2, a2, b2 = B / k ** b, A * k ** a, b, a
L = lambda N, Dt, A, B, a, b: E + A * N ** -a + B * Dt ** -b
Nopt = lambda A, B, a, b: (a * A / (b * B)) ** (1 / (a + b)) * (C / 6) ** (b / (a + b))
n1, n2 = Nopt(A, B, a, b), Nopt(A2, B2, a2, b2)
d1, d2 = C / 6 / n1, C / 6 / n2
Nx = math.sqrt(C / (6 * k))  # the 20-tokens-per-parameter configuration at this budget
same = max(abs(L(N, k * N, A, B, a, b) - L(N, k * N, A2, B2, a2, b2)) for N in (1e6, 1e8, 1e10, 1e12))
l1, l2 = L(1e8, 8e9, A, B, a, b), L(1e8, 8e9, A2, B2, a2, b2)
D['swap'] = {'A2': r(A2), 'B2': r(B2), 'D1_B': r(d1 / 1e9, 0), 'D2_B': r(d2 / 1e9, 0), 'factor': r(d1 / d2), 'Lmin1': r(L(n1, d1, A, B, a, b), 3),
             'Lmin2': r(L(n2, d2, A2, B2, a2, b2), 3), 'Nx_B': r(Nx / 1e9, 2), 'Dx_B': r(k * Nx / 1e9, 1), 'Lx': r(L(Nx, k * Nx, A, B, a, b), 3),
             'identical_at_20': same < 1e-12, 'diff_100M_80tpp_pct': r(abs(l2 - l1) / l1 * 100), 'L_100M_80': [r(l1, 3), r(l2, 3)]}

# 2. Inferential validity: 20 runs x 50 checkpoints, a share rho of the noise shared by a run (Figure 5)
de = F['design_effect']; g, m, rho = de['runs'], de['ckpts'], de['rho']
deff = 1 + (m - 1) * rho
cov = 2 * NormalDist().cdf(1.96 / math.sqrt(deff)) - 1
D['deff'] = {'deff': deff, 'effective_n': r(g * m / deff), 'se_factor': r(math.sqrt(deff)), 'coverage_pct': r(cov * 100, 0), 'naive_fp_pct': r((1 - cov) * 100, 0)}

# 3. Model validity: two formulas that agree on the runs and disagree at the target (Figure 6)
mv = F['model_validity']
f1 = lambda c: mv['L1'][0] + mv['L1'][1] * c ** mv['L1'][2]
f2 = lambda c: mv['L2'][1] * c ** mv['L2'][2]
grid = [mv['fit_lo'] * (mv['fit_hi'] / mv['fit_lo']) ** (i / 1000) for i in range(1001)]
D['mv'] = {'max_diff_in_range_pct': r(max(abs(f1(c) - f2(c)) / f1(c) for c in grid) * 100, 2), 'L1_target': r(f1(mv['target']), 2), 'L2_target': r(f2(mv['target']), 2),
           'diff_target_pct': r((f1(mv['target']) - f2(mv['target'])) / f1(mv['target']) * 100, 1)}
# the Chinchilla formula's minimum-loss exponent under C = 6ND, with Hoffmann's rounded exponents
D['chin_exponent'] = r(a * b / (a + b), 4)

# 4. Case 2: the follow-up experiment, predicted against observed reduction
D['followup'] = [{'C': c, 'pred': p, 'obs': o, 'ratio': (r(p / o, 1) if o > 0 else None)} for c, p, o in F['case2']['followup']]

# 5. Case 3: prediction error at 1e23 against fit RMSE, and coverage by extrapolation distance
D['case3_ratio'] = [{'fit': f[0], 'x': r(abs(f[4]) / f[1], 0)} for f in F['case3']['fits']]
D['coverage_pct'] = [r(a_ / n * 100, 0) for _, a_, n in F['case3']['coverage']]
D['coverage_n'] = sum(n for _, _, n in F['case3']['coverage'])

# 6. Case 4: how many times as many wrong picks, and regret on the restricted pairs
c4 = F['case4']
D['case4_x'] = [r(e / d, 1) for d, e in zip(c4['direct'], c4['extrap'])]
D['case4_alt_x'] = r(c4['alt'][0] / c4['direct'][0], 1)
rc4 = c4['restricted'][0][3][0]
D['case4_regret_x_restricted_20M'] = r(rc4[1] / rc4[0], 0)

json.dump(D, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w', encoding='utf-8'), indent=1)
print(json.dumps(D, indent=1)[:2500])
