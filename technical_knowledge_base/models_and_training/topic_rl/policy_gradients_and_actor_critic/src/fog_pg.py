"""Lesson 5's numbers and training curves on the fog (stage 6 of the RL course's world) and the doors.

Every number the lesson quotes that is not in the world's numbers.json comes from here; the output is
fog_pg.json, which make_data.py turns into the page's data part. Runs on a CPU in about a minute:
    ../../../../../.venv/bin/python3 fog_pg.py      (from this folder; numpy only)

The environment is the world's own Python reference (../../src/world/world.py): stage6(), result(), outcomes().
The policy is a softmax table: one row of 4 logits (up, down, left, right) per observation. The fog's agent sees
only which of its four sides are walls, so there are 4 observations: UL (a1), UD (b1 and d1, aliased), U (c1), UR (e1).
J(theta) is the policy's value, the average of V(a1) and V(e1) (the episode starts in either corner with
probability 1/2), computed exactly by solving the Bellman expectation equations of the 5 cells.
Sampled episodes are cut at CAP = 200 moves (none of the curves' policies needs that many on average).
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src', 'world'))
import world as W  # noqa: E402

g = W.stage6()
LIVE = g['live']
OBS = ['UL', 'UD', 'U', 'UR']
ACTS = ['up', 'down', 'left', 'right']
OI = {o: i for i, o in enumerate(OBS)}
CELL_OBS = {s: OI[W.obs(g, s)] for s in LIVE}
A1, E1 = W.cidx(g, 'a1'), W.cidx(g, 'e1')
CAP = 200
out = {}


def probs(th):
    e = np.exp(th - th.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def values(P):
    """Exact V of every live cell under the observation policy P (4 x 4), or None if some cell never finishes."""
    n = len(LIVE); ix = {s: i for i, s in enumerate(LIVE)}
    A = np.eye(n); b = np.zeros(n)
    for s in LIVE:
        for a in range(4):
            p = P[CELL_OBS[s], a]
            for q, ns, rw, dn, _ in W.outcomes(g, s, a):
                b[ix[s]] += p * q * rw
                if not dn:
                    A[ix[s], ix[ns]] -= p * q
    V = np.linalg.solve(A, b)
    return {W.cname(g, s): float(V[ix[s]]) for s in LIVE}


def J_of(P):
    V = values(P)
    return 0.5 * (V['a1'] + V['e1'])


def J(th):
    return J_of(probs(th))


def r6(x):
    return float(round(x, 6))


# ---------------------------------------------------------------- 1. why a stochastic policy
def pol(ul, ud, u, ur):
    return np.array([ul, ud, u, ur], float)


best_det = pol([0, 1, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 1, 0])     # UL down (pit), UD left, U down, UR left
Vd = values(best_det)
out['det'] = {'J': r6(J_of(best_det)), 'V_a1': r6(Vd['a1']), 'V_e1': r6(Vd['e1'])}
uni = np.full((4, 4), 0.25)
Vu = values(uni)
out['uniform'] = {'J': r6(J_of(uni)), 'V': {k: r6(v) for k, v in Vu.items()}}
scan = []
for k in range(1, 100):
    p = k / 100
    P = pol([0, 0, 0, 1], [0, 0, 1 - p, p], [0, 1, 0, 0], [0, 0, 1, 0])
    scan.append([p, r6(J_of(P)), r6(10 - 1 / p - 1 / (1 - p))])
out['scan'] = scan
assert all(abs(a - b) < 1e-6 for _, a, b in scan)
# epsilon-greedy around the deterministic policy that would be best if the aliased cells could be told apart
# (a1 right, UD towards c1, c1 down, e1 left): in the fog UD must pick one side, say left; eps = 0.1 spread over all 4 moves
eg = 0.1
Peg = np.full((4, 4), eg / 4)
for o, a in [(0, 3), (1, 2), (2, 1), (3, 2)]:
    Peg[o, a] += 1 - eg
out['eps_greedy'] = {'eps': eg, 'J': r6(J_of(Peg)), 'V_a1': r6(values(Peg)['a1']), 'V_e1': r6(values(Peg)['e1'])}

# ---------------------------------------------------------------- 2. the one-step case: the doors
M = np.array([0.4, 1.0, 0.7])
pi_d = np.ones(3) / 3
Jd = float(pi_d @ M)
grad_exact = pi_d * (M - Jd)                          # dJ/dtheta_k = pi_k (r_k - J)
scores = np.eye(3) - pi_d                             # row a: score of door a w.r.t. the logits, e_a - pi
r = W.Rng(1); a = int(r() * 3); rw = M[a] + W.gauss(r)  # one try, drawn by the course engine (seed 1)
avg_check = sum(pi_d[k] * M[k] * scores[k] for k in range(3))
# exact variance (summed over the 3 components) of the one-try estimate r (e_a - pi), rewards N(mean, 1)
def door_var(b):
    e2 = sum(pi_d[k] * ((M[k] - b) ** 2 + 1) * scores[k] @ scores[k] for k in range(3))
    return float(e2 - grad_exact @ grad_exact)
out['doors'] = {'means': M.tolist(), 'J': r6(Jd), 'grad': [r6(x) for x in grad_exact],
                'avg_check': [r6(x) for x in avg_check],
                'sample': {'seed': 1, 'door': a + 1, 'reward': r6(rw), 'score': [r6(x) for x in scores[a]],
                           'est': [r6(rw * x) for x in scores[a]], 'est_b': [r6((rw - Jd) * x) for x in scores[a]]},
                'expected_per_door': [[r6(M[k] * x) for x in scores[k]] for k in range(3)],
                'expected_per_door_b': [[r6((M[k] - Jd) * x) for x in scores[k]] for k in range(3)],
                'var_b0': r6(door_var(0.0)), 'var_bJ': r6(door_var(Jd))}

# ---------------------------------------------------------------- 3. one episode of the uniform policy, REINFORCE on it
def episode_world(seed, P):
    """An episode with the course engine's random numbers (world.Rng), so it is reproducible anywhere."""
    r = W.Rng(seed)
    s = A1 if r() < 0.5 else E1
    S, A, R = [], [], []
    for t in range(CAP):
        p = P[CELL_OBS[s]]
        u = r(); c = 0.0; act = 3
        for k in range(4):
            c += p[k]
            if u < c:
                act = k; break
        n, rew, dn, _ = W.result(g, s, act)
        S.append(s); A.append(act); R.append(rew)
        if dn:
            break
        s = n
    return S, A, R


# the first seed whose episode under the uniform policy reaches the goal in 4 to 6 moves and passes an aliased cell
for seed in range(1, 10000):
    S, A, R = episode_world(seed, uni)
    if R[-1] == 10 and 4 <= len(R) <= 6 and any(CELL_OBS[s] == 1 for s in S):
        break
G = [float(sum(R[t:])) for t in range(len(R))]
th0 = np.zeros((4, 4))
grad = np.zeros((4, 4))
for s, act, Gt in zip(S, A, G):
    o = CELL_OBS[s]; sc = -uni[o].copy(); sc[act] += 1; grad[o] += Gt * sc
ep = {'seed': seed, 'cells': [W.cname(g, s) for s in S], 'obs': [OBS[CELL_OBS[s]] for s in S],
      'actions': [ACTS[x] for x in A], 'rewards': R, 'returns': G,
      'next': [W.cname(g, W.result(g, s, x)[0]) for s, x in zip(S, A)],
      'grad': [[r6(x) for x in row] for row in grad]}
for alpha in (0.01, 0.1):
    ep['probs_after_%g' % alpha] = [[r6(x) for x in row] for row in probs(th0 + alpha * grad)]
# advantages of the uniform policy and the TD errors along the episode, exact critic and the all-zero critic
Q = {}
for s in LIVE:
    Q[W.cname(g, s)] = []
    for x in range(4):
        q = 0.0
        for p_, ns, rew, dn, _ in W.outcomes(g, s, x):
            q += p_ * (rew + (0 if dn else Vu[W.cname(g, ns)]))
        Q[W.cname(g, s)].append(r6(q))
out['uniform']['Q'] = Q
out['uniform']['A'] = {c: [r6(q - Vu[c]) for q in Q[c]] for c in Q}


def tdes(Vc):
    d = []
    for t in range(len(R)):
        nxt = 0.0 if t == len(R) - 1 else Vc[ep['cells'][t + 1]]
        d.append(R[t] + nxt - Vc[ep['cells'][t]])
    return d


def gae(d, lam):
    o = [0.0] * len(d); acc = 0.0
    for t in reversed(range(len(d))):
        acc = d[t] + lam * acc; o[t] = acc
    return o


zeroV = {c: 0.0 for c in Vu}
ep['V'] = [r6(Vu[c]) for c in ep['cells']]
ep['delta'] = [r6(x) for x in tdes(Vu)]
ep['delta0'] = [r6(x) for x in tdes(zeroV)]
ep['gae'] = {str(l): [r6(x) for x in gae(tdes(Vu), l)] for l in (0, 0.5, 0.95, 1)}
ep['gae0'] = {str(l): [r6(x) for x in gae(tdes(zeroV), l)] for l in (0, 0.5, 0.95, 1)}
out['episode'] = ep

# ---------------------------------------------------------------- 4. variance of the gradient estimate, with and without a baseline
Vo = np.array([Vu['a1'], Vu['b1'], Vu['c1'], Vu['e1']])     # the exact V of each observation (b1 and d1 are equal here)
rng = np.random.default_rng(1)


def run_ep(th, rng):
    P = probs(th); s = A1 if rng.random() < .5 else E1
    S, A, R = [], [], []
    for t in range(CAP):
        o = CELL_OBS[s]; a = rng.choice(4, p=P[o])
        n, rew, dn, _ = W.result(g, s, a)
        S.append(s); A.append(a); R.append(rew)
        if dn:
            return S, A, R, True, None
        s = n
    return S, A, R, False, s


NV = 20000
g0, g1 = [], []
for i in range(NV):
    Se, Ae, Re, _, _ = run_ep(th0, rng)
    Ge = np.cumsum(Re[::-1])[::-1]
    a0 = np.zeros((4, 4)); a1 = np.zeros((4, 4))
    for s, act, Gt in zip(Se, Ae, Ge):
        o = CELL_OBS[s]; sc = -uni[o].copy(); sc[act] += 1
        a0[o] += Gt * sc; a1[o] += (Gt - Vo[o]) * sc
    g0.append(a0.ravel()); g1.append(a1.ravel())
g0 = np.array(g0); g1 = np.array(g1)
h = 1e-6; ex = np.zeros(16)
for k in range(16):
    t = th0.ravel().copy(); t[k] += h; jp = J(t.reshape(4, 4)); t[k] -= 2 * h; jm = J(t.reshape(4, 4)); ex[k] = (jp - jm) / (2 * h)
out['variance'] = {'episodes': NV, 'seed': 1, 'var_no_baseline': r6(g0.var(0).sum()), 'var_baseline': r6(g1.var(0).sum()),
                   'mean_no_baseline_UD': [r6(x) for x in g0.mean(0)[4:8]], 'mean_baseline_UD': [r6(x) for x in g1.mean(0)[4:8]],
                   'exact_grad': [[r6(x) for x in ex[4 * i:4 * i + 4]] for i in range(4)]}


# ---------------------------------------------------------------- 5. learning curves: REINFORCE, with a learned baseline, one-step actor-critic
def minprob(th):
    p = probs(th)[1]
    return float(min(p[2], p[3]))


def learn(kind, alpha, n_eps, seed, aw=0.1, every=10, w0=None):
    rng = np.random.default_rng(seed); th = np.zeros((4, 4)); w = np.zeros(4) if w0 is None else np.array(w0, float); Js = []; Ms = []
    for k in range(n_eps):
        if k % every == 0:
            Js.append(J(th)); Ms.append(minprob(th))
        if kind == 'ac':
            s = A1 if rng.random() < .5 else E1
            for t in range(CAP):
                P = probs(th); o = CELL_OBS[s]; a = rng.choice(4, p=P[o])
                n, rew, dn, _ = W.result(g, s, a)
                d = rew + (0 if dn else w[CELL_OBS[n]]) - w[o]
                w[o] += aw * d
                sc = -P[o].copy(); sc[a] += 1; th[o] += alpha * d * sc
                if dn:
                    break
                s = n
            continue
        Se, Ae, Re, _, _ = run_ep(th, rng); Ge = np.cumsum(Re[::-1])[::-1]
        P = probs(th); gr = np.zeros((4, 4))
        for s, a, Gt in zip(Se, Ae, Ge):
            o = CELL_OBS[s]; sc = -P[o].copy(); sc[a] += 1
            gr[o] += (Gt - (w[o] if kind == 'base' else 0)) * sc
            if kind == 'base':
                w[o] += aw * (Gt - w[o])
        th += alpha * gr
    Js.append(J(th)); Ms.append(minprob(th))
    return Js, Ms


def summ(runs):
    A = np.array(runs)
    return {'mean': [r6(x) for x in A.mean(0)], 'p10': [r6(x) for x in np.percentile(A, 10, axis=0)],
            'p90': [r6(x) for x in np.percentile(A, 90, axis=0)], 'median': [r6(x) for x in np.median(A, 0)],
            'se': [r6(x) for x in A.std(0, ddof=1) / np.sqrt(len(A))]}


RUNS, NE = 20, 2000
CRUNS = 100   # the three learners of sections 3 to 5: 100 runs each (seeds 100 + i), so the chart and the tables share one set of numbers
curves = {'runs': CRUNS, 'episodes': NE, 'every': 10, 'alpha': 0.01, 'alpha_w': 0.1}
for kind in ('reinforce', 'base', 'ac'):
    res = [learn(kind, 0.01, NE, 100 + i) for i in range(CRUNS)]
    curves[kind] = {'J': summ([r[0] for r in res]), 'minp': summ([r[1] for r in res]),
                    'final_J': [r6(r[0][-1]) for r in res]}
res = [learn('reinforce', 0.03, NE, 100 + i) for i in range(RUNS)]
curves['reinforce_big'] = {'alpha': 0.03, 'J': summ([r[0] for r in res]), 'minp': summ([r[1] for r in res]),
                           'final_J': [r6(r[0][-1]) for r in res], 'final_minp': [r6(r[1][-1]) for r in res]}
# the learned baseline started at the exact values of the random policy (per observation: a1 and e1 share none, so
# UL = V(a1), UD = V(b1) = V(d1), U = V(c1), UR = V(e1)): how much of its early gap to REINFORCE is the start?
w_exact = [Vu['a1'], Vu['b1'], Vu['c1'], Vu['e1']]
A = np.array([learn('base', 0.01, 200, 100 + i, w0=w_exact)[0] for i in range(CRUNS)])
curves['base_exact_start'] = {'w0': [r6(x) for x in w_exact], '200': {'mean': r6(A[:, 20].mean()), 'se': r6(A[:, 20].std(ddof=1) / np.sqrt(CRUNS))}}
out['curves'] = curves


# ---------------------------------------------------------------- 6. PPO: several epochs on each batch, without and with the clip
def ppo(lr, epochs, clip, seed, batches=150, N=16, lam=0.95, vlr=0.5):
    rng = np.random.default_rng(seed); th = np.zeros((4, 4)); V = np.zeros(4)
    Js = [J(th)]; Ms = [minprob(th)]; ratios = []
    for b in range(batches):
        data = []
        for i in range(N):
            Se, Ae, Re, dn, last = run_ep(th, rng); O = [CELL_OBS[s] for s in Se]
            v = [V[o] for o in O] + [0.0 if dn else V[CELL_OBS[last]]]
            d = [Re[t] + v[t + 1] - v[t] for t in range(len(Re))]
            adv = gae_list = [0.0] * len(Re); acc = 0.0
            for t in reversed(range(len(Re))):
                acc = d[t] + lam * acc; adv[t] = acc
            Ge = np.cumsum(Re[::-1])[::-1]
            data += list(zip(O, Ae, adv, Ge))
        O = np.array([x[0] for x in data]); Aa = np.array([x[1] for x in data])
        Ad = np.array([x[2] for x in data]); Gg = np.array([x[3] for x in data])
        old = probs(th)[O, Aa]
        for e in range(epochs):
            P = probs(th); rt = P[O, Aa] / old
            if clip is None:
                use = np.ones_like(rt, bool)
            else:   # the clipped objective's gradient is zero where the clip is active and the min picks it
                use = ~(((Ad > 0) & (rt > 1 + clip)) | ((Ad < 0) & (rt < 1 - clip)))
            gr = np.zeros((4, 4))
            for o, a, ad, rr, u in zip(O, Aa, Ad, rt, use):
                if u:
                    sc = -P[o].copy(); sc[a] += 1; gr[o] += ad * rr * sc
            th += lr * gr / len(O)
        rt = probs(th)[O, Aa] / old
        ratios.append(float(np.max(np.abs(np.log(rt)))))
        for o in range(4):
            m = O == o
            if m.any():
                V[o] += vlr * (Gg[m].mean() - V[o])
        Js.append(J(th)); Ms.append(minprob(th))
    return Js, Ms, ratios


ppo_out = {'lr': 0.5, 'episodes_per_batch': 16, 'batches': 150, 'lambda': 0.95, 'eps': 0.2, 'runs': RUNS}
for name, ep_n, clip in (('one_epoch', 1, None), ('ten_unclipped', 10, None), ('ten_clipped', 10, 0.2)):
    res = [ppo(0.5, ep_n, clip, 200 + i) for i in range(RUNS)]
    Js = np.array([r[0] for r in res]); Ms = np.array([r[1] for r in res])
    ppo_out[name] = {'J': summ(np.maximum(Js, -1e9)), 'minp': summ(Ms),
                     'final_J': [r6(max(x, -1e9)) for x in Js[:, -1]], 'final_minp': [r6(x) for x in Ms[:, -1]],
                     'collapsed': int((Ms[:, -1] < 0.01).sum()),
                     'max_log_ratio_median': r6(float(np.median([max(r[2]) for r in res])))}
out['ppo'] = ppo_out

with open(os.path.join(HERE, 'fog_pg.json'), 'w') as f:
    json.dump(out, f, indent=1)

# the lines the page quotes
print('uniform J %.2f, best deterministic %.2f (a1 %.0f, e1 %.0f), eps-greedy(0.1) %.2f' % (out['uniform']['J'], out['det']['J'], out['det']['V_a1'], out['det']['V_e1'], out['eps_greedy']['J']))
print('doors: J %.2f, exact gradient %s, try (seed 1): door %d pays %.3f, variance %.3f -> %.3f with b = J' % (Jd, [round(x, 3) for x in grad_exact], a + 1, rw, out['doors']['var_b0'], out['doors']['var_bJ']))
print('episode seed %d: %s, actions %s, rewards %s, returns %s' % (seed, ep['cells'], ep['actions'], R, G))
print('variance of the episode gradient at the uniform policy: %.0f without a baseline, %.0f with V' % (out['variance']['var_no_baseline'], out['variance']['var_baseline']))
for k in ('reinforce', 'base', 'ac'):
    c = curves[k]['J']['mean']
    print('%-9s J after 0, 200, 500, 2000 episodes: %.2f %.2f %.2f %.2f' % (k, c[0], c[20], c[50], c[-1]))
rb = curves['reinforce_big']
print('REINFORCE alpha 0.03: final J mean %.2f; runs with min(p left, p right) in UD below 0.01: %d of %d' % (np.mean(rb['final_J']), sum(x < 0.01 for x in rb['final_minp']), RUNS))
for k in ('one_epoch', 'ten_unclipped', 'ten_clipped'):
    c = ppo_out[k]
    print('PPO %-13s median J after 10, 50, 150 batches: %.2f %.2f %.2f; collapsed runs %d of %d' % (k, c['J']['median'][10], c['J']['median'][50], c['J']['median'][-1], c['collapsed'], RUNS))
for k in ('reinforce', 'base', 'ac'):
    c = out['curves'][k]['J']
    print('%d runs, %-9s J after 200 episodes %.2f +- %.2f (s.e.), after 500 %.2f +- %.2f, after 2000 %.2f' % (CRUNS, k, c['mean'][20], c['se'][20], c['mean'][50], c['se'][50], c['mean'][-1]))
for k in ('reinforce', 'base', 'ac'):
    fj = np.array(out['curves'][k]['final_J'])
    print('%-9s after 2000 episodes: median %.2f, runs ending below 0 (collapsed to a fixed move in the aliased cells): %d of %d' % (k, np.median(fj), int((fj < 0).sum()), CRUNS))
print('reinforce alpha 0.01, mean over 100 runs of min(p left, p right) in UD after 2000 episodes: %.2f' % np.mean(out['curves']['reinforce']['minp']['mean'][-1]))
be = out['curves']['base_exact_start']['200']
print('learned baseline started at the exact values: J after 200 episodes %.2f +- %.2f (100 runs)' % (be['mean'], be['se']))
print('actor-critic after 160 episodes (10 PPO batches of 16): median %.2f, mean %.2f (100 runs)' % (out['curves']['ac']['J']['median'][16], out['curves']['ac']['J']['mean'][16]))
