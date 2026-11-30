"""Recompute every number the page takes from the post, from the post's own formula and figure data.

usage (from this src/ folder):  OMP_NUM_THREADS=2 nice -n 15 uv run --no-project --with numpy python recompute.py
Writes inputs/recompute.json, which the page's checks (check_page.mjs) compare the in-browser C(r) and the prose against.

1. C(r) for one m x n matrix three ways: Monte Carlo of E[sum of the top-r squared singular values of a Gaussian
   matrix] / (2 ln 2) (seeded), the Marchenko-Pastur closed form of the post's Appendix A (solved for phi by bisection,
   the same method the page's JS uses), and the authors' own theory curve (Figure 3's data).
2. The low-rank and full-rank limits (1.40 and 1.32 bits per LoRA parameter; mn / (2 ln 2) bits).
3. Figure 3: measured against theory at each rank. Figure 4: super-additivity at the observed 16k steps and extrapolated.
4. Figure 8: prediction errors, how many within 5%, the direction, and how much of each real-data run was observed.
5. Figure 4's extrapolation refitted: the log-logistic through the four observed budgets (2k, 4k, 8k, 16k steps).
"""
import json, math
import numpy as np

F = json.load(open('inputs/figures.json', encoding='utf-8'))
LN2 = math.log(2)
R = {}


def mp_C(m, n, r):
    """the post's closed form (Appendix A): r(phi) and C(r(phi)), phi in [0, pi]; m <= n"""
    m, n = min(m, n), max(m, n)
    if r >= m: return m * n / (2 * LN2)
    g = m / n; sg = math.sqrt(g)
    def r_of(p):
        return m * ((1 + g) * p - 2 * sg * math.sin(p) - 2 * (1 - g) * math.atan((1 - sg) / (1 + sg) * math.tan(p / 2))) / (2 * math.pi * g)
    lo, hi = 0.0, math.pi
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if r_of(mid) < r else (lo, mid)
    p = (lo + hi) / 2
    return m * n / (2 * LN2) * (p - math.sin(p) * math.cos(p)) / math.pi


def mc_C(m, n, ranks, samples=8, seed=0):
    rng = np.random.default_rng(seed)
    acc = np.zeros(min(m, n))
    for _ in range(samples):
        s = np.linalg.svd(rng.standard_normal((m, n)), compute_uv=False)
        acc += np.cumsum(s ** 2)
    acc /= samples
    return {r: float(acc[r - 1] / (2 * LN2)) for r in ranks}


m, n = 512, 1024
ranks = [1, 4, 8, 16, 32, 64, 128, 256, 384, 512]
mc = mc_C(m, n, ranks)
th = dict((int(r), b) for r, b in F['fig3']['theory'])
R['C_vproj'] = [{'rank': r, 'mp': round(mp_C(m, n, r), 1), 'mc': round(mc[r], 1), 'authors': round(th[r], 1) if r in th else None,
                 'mp_vs_mc_pct': round(100 * (mp_C(m, n, r) / mc[r] - 1), 2)} for r in ranks]
R['full_rank_bits'] = round(m * n / (2 * LN2), 1)
bpp_low = lambda m, n: (0.5 + math.sqrt(m * n) / (m + n)) / LN2
R['bpp_low_vproj'] = round(bpp_low(512, 1024), 4)
R['bpp_low_upproj'] = round(bpp_low(1024, 3584), 4)
R['bpp_full_vproj'] = round(m * n / (2 * LN2) / (512 * 1536), 4)
R['slope_lowrank_bits'] = round((math.sqrt(m) + math.sqrt(n)) ** 2 / (2 * LN2), 1)
# MP vs MC worst gap over ranks 4..512 (the post: "within 0.4%")
R['mp_vs_mc_max_abs_pct_r4up'] = max(abs(x['mp_vs_mc_pct']) for x in R['C_vproj'] if x['rank'] >= 4)
R['mp_vs_mc_r1_pct'] = [x['mp_vs_mc_pct'] for x in R['C_vproj'] if x['rank'] == 1][0]

R['fig3'] = [{'rank': x['rank'], 'measured_bits': x['bits'], 'kb': round(x['bits'] / 8000, 2), 'theory_bits': round(th[x['rank']], 1),
              'ratio': round(x['bits'] / th[x['rank']], 3), 'bpp': round(x['bits'] / x['params'], 3)} for x in F['fig3']['measured']]

rows = F['fig4']['rows']
R['fig4'] = [{'name': r['name'], 'params': r['params'], 'bpp_inf': round(r['bpp_inf'], 2), 'bpp_16k': round(r['bpp_16k'], 2),
              'extrap_gain_pct': round(100 * (r['bpp_inf'] / r['bpp_16k'] - 1), 1), 'theory': round(r['theory_bpp'], 2)} for r in rows]
one = [r for r in rows if r['name'] == 'top 1 MLP'][0]; all24 = [r for r in rows if r['name'] == 'top 24 MLPs'][0]
R['superadd_16k'] = round(all24['bpp_16k'] / one['bpp_16k'], 2)
R['superadd_inf'] = round(all24['bpp_inf'] / one['bpp_inf'], 2)

# refit: bits(T) = B T^c / (T^c + tau^c) through the four observed end points of each Figure 4 row
def fit_ll(pts):
    T = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts], float)
    best = None
    for c in np.exp(np.linspace(math.log(0.1), math.log(5), 300)):
        for tau in np.exp(np.linspace(math.log(10), math.log(1e7), 400)):
            f = T ** c / (T ** c + tau ** c); B = (f @ y) / (f @ f)
            e = float(((B * f - y) ** 2).sum())
            if best is None or e < best[0]: best = (e, B, c, tau)
    return best
R['fig4_refit'] = []
for r in rows:
    if r['layers'] == 0: continue
    pts = [(T, (r['base'] - L) * r['tokens']) for T, L in r['ends']]
    e, B, c, tau = fit_ll(pts)
    R['fig4_refit'].append({'name': r['name'], 'points': len(pts), 'bpp_inf_refit': round(B / r['params'], 2), 'bpp_inf_post': round(r['bpp_inf'], 2),
                            'bpp_16k': round(r['bpp_16k'], 2), 'tau': round(tau), 'c': round(c, 2), 'rmse_bits': round(math.sqrt(e / len(pts)))})

errs = []
for part, name in (('top_mlp', 'mlp[23]'), ('whole_model', 'All-linear')):
    for d in F['fig8'][part]['datasets']:
        e = 100 * (d['pred'] / d['meas'] - 1)
        errs.append({'set': name, 'label': d['label'], 'tokens': d['tokens'], 'bits': d['bits'], 'pred': d['pred'], 'meas': d['meas'], 'ub': d['upper_bound'],
                     'err_pct': round(e, 1), 'within5': abs(e) <= 5, 'run_rank': d['run_rank'], 'run_last_step': d['run_last_step'],
                     'observed_share': d['run_share_last'], 'extrapolated_share': d['run_share_inf'],
                     'tested_ranks': sorted(int(k) for k in d['shares_inf']), 'meas_outside_tested': not (min(int(k) for k in d['shares_inf']) <= d['meas'] <= max(int(k) for k in d['shares_inf']))})
R['fig8'] = errs
R['fig8_n'] = len(errs)
R['fig8_within5'] = sum(e['within5'] for e in errs)
R['fig8_over'] = sum(e['pred'] > e['meas'] for e in errs)
R['fig8_median_abs_err'] = round(float(np.median([abs(e['err_pct']) for e in errs])), 1)
R['fig8_outside_tested'] = [e['set'] + ' ' + e['label'] for e in errs if e['meas_outside_tested']]
R['fig7'] = [{'label': f['label'], 'slope': round(f['k'], 2), 'ci95': [round(f['ci95'][0], 2), round(f['ci95'][1], 2)], 'runs': f['runs']} for f in F['fig7']['families']]

json.dump(R, open('inputs/recompute.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for k, v in R.items():
    print(k, json.dumps(v, ensure_ascii=False)[:900])
