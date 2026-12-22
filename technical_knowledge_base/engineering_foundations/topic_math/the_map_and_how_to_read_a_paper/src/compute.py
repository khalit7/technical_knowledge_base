"""Every number of the Reading tab that no lesson has printed. NumPy, CPU. Writes out/numbers.json and parts/22_js_mp_data.js.
usage (any folder): ~/kb_data/math/venv/bin/python compute.py"""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N = {}
ln = np.log
soft = lambda z: np.exp(z - z.max()) / np.exp(z - z.max()).sum()
kl = lambda a, b: float(np.sum(a * ln(a / b)))
x = np.array([2., 1.]); W = np.array([[1., 0.], [0., 1.], [1., -2.]]); y = np.array([0., 0., 1.]); z = W @ x; q = soft(z); eta = .1
W2 = W - eta * np.outer(q - y, x); z2 = W2 @ x; q2 = soft(z2)
N['q'] = q; N['z2'] = z2; N['q2'] = q2; N['loss'] = -ln(q[2]); N['loss2'] = -ln(q2[2])
# DPO: preferred sat, other cat; the reference is the model before the update; beta = 1
up, down = ln(q2[2] / q[2]), ln(q2[0] / q[0]); m = up - down
N['dpo'] = dict(up=up, down=down, margin=m, sig=1 / (1 + np.exp(-m)), loss=ln(1 + np.exp(-m)), start=ln(2), swapped=ln(1 + np.exp(m)), beta01=ln(1 + np.exp(-.1 * m)), beta10=ln(1 + np.exp(-10 * m)))
# LoRA: the update of lesson 0 is a thin pair
B = -eta * (q - y)[:, None]; A = x[None, :]; assert np.allclose(W + B @ A, W2)
N['lora'] = dict(B=B[:, 0], Ax=(A @ x)[0], BAx=(B @ A @ x), h=W @ x + B @ A @ x, dW=B @ A, s=np.linalg.svd(B @ A, compute_uv=False))
# RLHF: reward 1 for sat, else 0; penalty beta * ln(pi / reference), averaged over the policy
klr = kl(q2, q); r = np.array([0., 0., 1.])
def path(s):                                     # policies between: sat has the probability s, cat and dog keep their proportion; for a reward that only looks at sat these are the best ones (check below)
    return np.array([(1 - s) * q[0] / (q[0] + q[1]), (1 - s) * q[1] / (q[0] + q[1]), s])
obj = lambda p, b: float(p @ r - b * kl(p, q))
best = {}
for b in (.1, .5, 1., 10.):
    p = q * np.exp(r / b); p /= p.sum()          # the best policy: reference x e^(reward / beta), normalised
    assert np.allclose(p, path(p[2]))
    grid = [obj(path(s), b) for s in np.linspace(.001, .999, 9990)]; assert max(grid) <= obj(p, b) + 1e-9
    rng = np.random.default_rng(0); assert max(obj(v, b) for v in rng.dirichlet([1, 1, 1], 20000)) <= obj(p, b) + 1e-9
    best[str(b)] = dict(p=p, obj=obj(p, b), kl=kl(p, q))
pen = ln(q2 / q)
# round 1: the best model solved for the reward, and the loss it leads to
b1 = best['1.0']['p']; Z = float(np.sum(q * np.exp(r))); back = ln(b1 / q) + ln(Z); assert np.allclose(back, r) and np.allclose(b1, soft(z + r))
N['dpo_from_best'] = dict(best=b1, sum=Z, lnsum=ln(Z), logs=ln(b1 / q), pref=1 / (1 + np.exp(-1.)), gap=kl(q2, b1)); dm = ln(q2 / q); assert np.allclose(q * np.exp(dm) / np.sum(q * np.exp(dm)), q2)   # every model is the best one for the rewards beta x ln(model / old)
assert [round(float(v), 3) for v in q * np.exp(dm)] == [.571, .259, .170] and [round(float(v), 3) for v in dm] == [-.153, .057, .635]   # step 4 by hand
import itertools; pr = list(itertools.permutations(range(3), 2)); sg = lambda t: 1 / (1 + np.exp(-t)); m_ = z.copy()   # DPO on all pairs, choices drawn by the assumption: the minimum is the best model
for _ in range(20000):
    gr = np.zeros(3)
    for i, j in pr: e_ = sg((m_ - z)[i] - (m_ - z)[j]) - sg(r[i] - r[j]); gr[i] += e_; gr[j] -= e_
    m_ = m_ - .1 * gr
assert np.allclose(soft(m_), b1, atol=1e-6)
g = np.linspace(-3, 5, 80001); w = 1 / (1 + np.exp(-1.)); assert abs(g[np.argmin(w * ln(1 + np.exp(-g)) + (1 - w) * ln(1 + np.exp(g)))] - 1) < 1e-3   # preferences drawn at 73.1%: the DPO loss is lowest at a difference of 1
assert abs(obj(q2, 1.) - (ln(Z) - kl(q2, b1))) < 1e-12
N['rlhf'] = dict(kl=klr, obj_before=obj(q, 1.), obj1=obj(q2, 1.), pen=pen, terms=r - pen, best=best)
# cross-entropy four ways: the averages
p = np.array([.25, .25, .5]); s = -ln(q)
N['ce'] = dict(surprise=s, avg=float(p @ s), H=-float(p @ ln(p)), KL=kl(p, q), data=float(np.mean([s[0], s[1], s[2], s[2]])), lik=float(q[0] * q[1] * q[2] ** 2), nceroom=ln(3) - s[2])
# curvature three ways on sat's q(1 - q)
v = q * (1 - q); N['curv'] = dict(v=v)
h = 1e-3; L = lambda d, t: -ln(soft(z + np.array([0, 0, d]))[t]); N['curv']['second'] = [float((L(h, t) - 2 * L(0, t) + L(-h, t)) / h ** 2) for t in range(3)]
for d in (.1, .5): N['curv'][f'kl{d}'] = kl(q, soft(z + np.array([0, 0, d]))); N['curv'][f'half{d}'] = .5 * v[2] * d * d
slope = q[2] - y[2]; N['curv']['slope_var_model'] = float(q[2] * (q[2] - 1) ** 2 + (1 - q[2]) * q[2] ** 2); N['curv']['slope_mean_truth'] = float(.5 * (q[2] - 1) + .5 * q[2]); N['curv']['slope_sq_truth'] = float(.5 * (q[2] - 1) ** 2 + .5 * q[2] ** 2); N['curv']['truth_var'] = .25
N['curv']['se100'] = float(np.sqrt(v[2] / 100)); N['curv']['se100_truth'] = float(np.sqrt(.25 / 100)); N['curv']['se_score'] = float(1 / np.sqrt(100 * v[2]))
rng = np.random.default_rng(1); c = rng.binomial(100, q[2], 200000); N['curv']['sim_se'] = float((c / 100).std())
c4 = rng.binomial(10000, q[2], 200000) / 10000; N['curv']['sim_score'] = float(ln(c4 / (1 - c4)).std()); N['curv']['se_score_1e4'] = float(1 / np.sqrt(10000 * v[2]))
Hz = np.diag(q) - np.outer(q, q); N['curv']['lam_one'] = float(np.linalg.eigvalsh(Hz).max() * (x @ x))
# four methods on lesson 10's ravine, from (10, 1)
def walk(eta, beta, n):
    w = np.array([10., 1.]); u = np.zeros(2); out = [w.copy()]
    for _ in range(n): u = beta * u + np.array([1., 10.]) * w; w = w - eta * u; out.append(w.copy())
    return np.array(out)
need = lambda P: int(next(i for i in range(len(P)) if np.all(np.linalg.norm(P[i:], axis=1) <= .01 * np.linalg.norm(P[0]))))
gd, mo = walk(2 / 11, 0, 200), walk(.2, .5, 200)
N['walk'] = dict(gd=gd[:24], mo=mo[:24], gd_n=need(gd), mo_n=need(mo))
# the ELBO of lesson 20's small VAE: z ~ N(0, 1), x | z ~ N(z, 1/4), x = 1.5, guess N(0.9, 0.3)
mu, var = .9, .3; rec = -.5 * ln(2 * np.pi * .25) - ((1.5 - mu) ** 2 + var) / .5; kp = .5 * (mu ** 2 + var - 1 - ln(var)); ev = -.5 * ln(2 * np.pi * 1.25) - 1.5 ** 2 / 2.5
post = (1.2, .2); gap = .5 * (ln(post[1] / var) + (var + (mu - post[0]) ** 2) / post[1] - 1); prior_rec = -.5 * ln(2 * np.pi * .25) - (1.5 ** 2 + 1) / .5
N['vae'] = dict(rec=rec, kl=kp, elbo=rec - kp, ev=ev, gap=gap, prior_guess=prior_rec, best=float(-.5 * ln(2 * np.pi * .25) - ((1.5 - 1.2) ** 2 + .2) / .5 - .5 * (1.44 + .2 - 1 - ln(.2)))); assert abs(rec - kp + gap - ev) < 1e-12
def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (np.ndarray, list, tuple)): return [clean(v) for v in (o.tolist() if isinstance(o, np.ndarray) else o)]
    return round(float(o), 12) if isinstance(o, (float, np.floating)) else o
N = clean(N); os.makedirs(os.path.join(H, 'out'), exist_ok=True)
json.dump(N, open(os.path.join(H, 'out/numbers.json'), 'w'), indent=1)
rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, list) else round(o, 6) if isinstance(o, float) else o
open(os.path.join(H, 'parts/22_js_mp_data.js'), 'w').write('// numbers of this page (written by compute.py)\nwindow.MP=' + json.dumps(rd({k: N[k] for k in ('q', 'q2', 'dpo', 'rlhf', 'ce', 'curv', 'walk')}), separators=(',', ':')) + ';\n')
if __name__ == '__main__': print(json.dumps(rd({k: v for k, v in N.items() if k != 'walk'}), indent=0)); print(N['walk']['gd_n'], N['walk']['mo_n'], N['walk']['mo'][:14])
