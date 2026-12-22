"""The Advanced tab's worked numbers (A2 to A5), taken over from lesson 10's page. usage (in src/): python recompute.py; writes numbers.json."""
import json, math
import numpy as np
N = {}; put = lambda k, v, d=4: N.__setitem__(k, np.round(v, d).tolist())
D = json.load(open('inputs/lr_data.json')); x1, s1, X2, lam = np.array(D['x1']), np.array(D['s']), np.array(D['X2']), D['lam']
f1 = lambda w: float(np.mean(np.logaddexp(0, -s1 * w * x1)) + .5 * lam * w * w)
g1 = lambda w: float(np.mean(-s1 * x1 / (1 + np.exp(s1 * w * x1))) + lam * w)
def h1(w): p = 1 / (1 + np.exp(-s1 * w * x1)); return float(np.mean(x1 * x1 * p * (1 - p)) + lam)
Lb = float(np.mean(x1 * x1)) / 4 + lam; put('beta', Lb, 3); put('eta', 1 / Lb, 2)
for start in (0., 8.):
    w = start; nt = [w]
    for _ in range(4 if start else 6): w -= g1(w) / h1(w); nt.append(w)
    w = start; gd = [w]
    for _ in range(30): w -= g1(w) / Lb; gd.append(w)
    put(f'newton_{int(start)}', nt, 3); put(f'gd_{int(start)}', gd, 3); put(f'at_{int(start)}', [f1(start), g1(start), h1(start)], 4)
w = 0.
for _ in range(60): w -= g1(w) / h1(w)
put('wstar', w, 3); put('hstar', h1(w), 4); put('gd_factor', 1 - h1(w) / Lb, 2)
f2 = lambda w: float(np.mean(np.logaddexp(0, -s1 * (X2 @ w))) + .5 * lam * w @ w); a, b = np.array([.2, 2.6]), np.array([6.3, -1.])
put('chord', (f2(a) + f2(b)) / 2, 3); put('loss_mid', f2((a + b) / 2), 3)
R = json.load(open('inputs/lr_out.json'))['summary']; N['iterations_to_1e-6'] = R['iters_to_1e-6']; N['lbfgs_evaluations'] = R['lbfgs_nfev_to_1e-6']; N['newton_gaps'] = [float('%.2g' % max(v, 0)) for v in R['newton_gaps'][:9]]
put('conditions', [R['kappa_0'], R['kappa_star']], 1); put('L_global', R['L_global'], 2); put('gd_final_gap', R['gd_final_gap'], 4); put('sklearn_difference', R['sklearn_max_abs_diff'], 7)
put('jensen', [math.log(2.5), .5 * math.log(4)], 3); put('circle', [1 / math.sqrt(2), 1 / math.sqrt(2), math.sqrt(2)], 3)
e = np.exp([2., 1, 0]); put('softmax', e / e.sum(), 3); sig = lambda z: 1 / (1 + math.exp(-z))
for p in (.5, .9):
    F = p * (1 - p); d = math.sqrt(.02 / F); q = sig(math.log(p / (1 - p)) + d); put(f'policy_{p}', [F, d, q, p * math.log(p / q) + (1 - p) * math.log((1 - p) / (1 - q))], 4)
json.dump(N, open('numbers.json', 'w'), indent=1); print(json.dumps(N))
