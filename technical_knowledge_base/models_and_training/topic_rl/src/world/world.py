"""The RL course's running world: the reference implementation (Python 3.12, standard library only).

Same algorithms, same order of floating-point operations and the same random numbers as world.js, so check_world.mjs can
compare every number. Rules that keep the two bit for bit equal: no sum()/statistics/numpy on compared numbers (plain loops),
powers by repeated multiplication, and ln/cos written with + - * / only (V8 and libm differ in the last bit of log and cos,
which flipped about 6% of Gaussian draws in a test on 2026-12-16).

usage: .venv/bin/python3 world.py   (writes numbers.json next to this file)
"""
import json, math, os
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
M32 = 0xFFFFFFFF
INF = float('inf')

# ---------------- random numbers ----------------
def imul(a, b):
    return (a * b) & M32


class Rng:
    """mulberry32, bit for bit RLW.rng (and the RL pages' existing rng)."""
    def __init__(self, seed):
        self.a = seed & M32

    def __call__(self):
        self.a = (self.a + 0x6D2B79F5) & M32
        t = self.a
        t = imul(t ^ (t >> 15), t | 1)
        t = (t ^ ((t + imul(t ^ (t >> 7), t | 61)) & M32)) & M32
        return ((t ^ (t >> 14)) & M32) / 4294967296


def hs(seed, a, b):
    """Derive a sub-seed (as the model-free page does)."""
    return (seed * 7919 + a * 104729 + b * 15485863 + 13) % 4294967296


LN2 = 0.6931471805599453
PI = 3.141592653589793


def ln(x):
    """Natural log from + - * / only (x > 0): x = m 2^e, m in [0.7071, 1.4142), ln m = 2 atanh((m-1)/(m+1))."""
    e = 0
    while x >= 1.4142135623730951:
        x = x / 2; e += 1
    while x < 0.7071067811865476:
        x = x * 2; e -= 1
    z = (x - 1) / (x + 1); z2 = z * z
    s = 0.0
    for k in range(13, 0, -1):          # 1/(2k-1) terms, Horner
        s = s * z2 + 1 / (2 * k - 1)
    return 2 * z * s + e * LN2


def cos2pi(v):
    """cos(2 pi v) for v in [0, 1), from + - * / only: x = 2 pi v - pi in [-pi, pi), cos(2 pi v) = -cos(x), Taylor in x^2."""
    x = 2 * PI * v - PI; x2 = x * x
    s = 1.0
    for k in range(22, 0, -1):          # 1 - x2/(2*1) (1 - x2/(4*3) (...))
        s = 1 - x2 / ((2 * k) * (2 * k - 1)) * s
    return -s


def sqrt(x):
    return math.sqrt(x) if x > 0 else 0.0   # IEEE sqrt is correctly rounded in both languages (not x ** 0.5)


def gauss(r):
    """Box-Muller with the shared ln and cos: two uniforms per draw."""
    u = r(); v = r()
    return sqrt(-2 * ln(1 - u)) * cos2pi(v)


# ---------------- grids ----------------
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # U D L R (row, column)
ACT = 'UDLR'
PERP = [[2, 3], [2, 3], [0, 1], [0, 1]]     # U, D slip to L, R; L, R slip to U, D


def cname(g, i):
    return chr(97 +  i % g['w']) + str(i // g['w'] + 1)


def cidx(g, name):
    return (int(name[1:]) - 1) * g['w'] + (ord(name[0]) - 97)


def make_grid(w, h, start, terminals, walls=(), cliff=(), cliff_reward=-100, step_reward=-1, slip=0.0, name=''):
    """terminals: {cell name: reward of the move that enters it}. A move into the outer wall or a wall cell stays put.
    A move into a cliff cell gives cliff_reward and sends the agent to start (the episode goes on). slip: probability of each perpendicular way."""
    g = {'name': name, 'w': w, 'h': h, 'n': w * h, 'slip': slip, 'step': step_reward, 'cliffR': cliff_reward}
    g['start'] = cidx(g, start)
    g['term'] = {cidx(g, k): v for k, v in terminals.items()}
    g['walls'] = set(cidx(g, k) for k in walls)
    g['cliff'] = set(cidx(g, k) for k in cliff)
    g['live'] = [i for i in range(g['n']) if i not in g['walls'] and i not in g['term'] and i not in g['cliff']]
    return g


def move(g, s, d):
    r, c = divmod(s, g['w'])
    nr, nc = r + DIRS[d][0], c + DIRS[d][1]
    if nr < 0 or nr >= g['h'] or nc < 0 or nc >= g['w']:
        return s
    n = nr * g['w'] + nc
    return s if n in g['walls'] else n


def result(g, s, d):
    """(next state, reward, done, fell) of moving in direction d from s."""
    n = move(g, s, d)
    if n in g['cliff']:
        return g['start'], g['cliffR'], False, True
    if n in g['term']:
        return n, g['term'][n], True, False
    return n, g['step'], False, False


def outcomes(g, s, a):
    """[(p, next, reward, done, direction taken)]: intended first, then the two perpendicular ways."""
    if g['slip'] == 0:
        n, rw, dn, _ = result(g, s, a)
        return [(1.0, n, rw, dn, a)]
    out = [(1 - 2 * g['slip'],) + result(g, s, a)[:3] + (a,)]
    for d in PERP[a]:
        out.append((g['slip'],) + result(g, s, d)[:3] + (d,))
    return out


def step(g, s, a, r):
    """Sample one move: returns (next, reward, done, direction taken, fell). Uses one uniform only when the floor slips."""
    d = a
    if g['slip'] > 0:
        u = r()
        if u < 1 - 2 * g['slip']:
            d = a
        elif u < 1 - g['slip']:
            d = PERP[a][0]
        else:
            d = PERP[a][1]
    n, rw, dn, fell = result(g, s, d)
    return n, rw, dn, d, fell


# the stages
def stage1():
    return make_grid(4, 4, 'a1', {'d4': -1}, name='1. The room')


def stage2():
    return make_grid(4, 4, 'a1', {'d4': -1}, slip=0.1, name='2. The slippery floor')


stage3 = stage2   # the same world; only what the agent is told changes


def stage4(w=6):
    cols = [chr(97 +  c) for c in range(w)]
    return make_grid(w, 4, 'a4', {cols[-1] + '4': -1}, cliff=[c + '4' for c in cols[1:-1]], name='4. The cliff')


def stage5():
    walls = ['F%d' % r for r in range(1, 16)] + ['K%d' % r for r in range(6, 21)] + ['P%d' % r for r in range(1, 16)]
    return make_grid(20, 20, 'a1', {'t20': -1}, walls=walls, name='5. The big room')


def stage6():
    return make_grid(5, 2, 'a1', {'a2': -10, 'c2': 10, 'e2': -10}, walls=['b2', 'd2'], name='6. The fog')


def xy(g, s):
    """Stage 5's input: (x, y) in [0, 1], x from left to right, y from top to bottom."""
    return ((s % g['w']) / (g['w'] - 1), (s // g['w']) / (g['h'] - 1))


# ---------------- policies and Bellman backups ----------------
def uniform(g):
    return {s: [0.25, 0.25, 0.25, 0.25] for s in g['live']}


def det_policy(g, acts):
    """acts: {state: action index} -> policy table."""
    return {s: [1.0 if a == acts[s] else 0.0 for a in range(4)] for s in g['live']}


def q_backup(g, V, s, a, gamma):
    q = 0.0
    for p, n, rw, dn, _ in outcomes(g, s, a):
        q = q + p * (rw + (0.0 if dn else gamma * V[n]))
    return q


def v_backup(g, V, pi, s, gamma):
    v = 0.0
    for a in range(4):
        if pi[s][a] > 0:
            v = v + pi[s][a] * q_backup(g, V, s, a, gamma)
    return v


def zeros(g):
    return [0.0] * g['n']


def policy_eval(g, pi, gamma, in_place=False, theta=1e-10, max_sweeps=100000):
    """Iterative policy evaluation from V = 0; history[k] = V after k sweeps (history[0] all zero)."""
    V = zeros(g); hist = [V[:]]; deltas = []
    for k in range(max_sweeps):
        src = V if in_place else V[:]
        delta = 0.0
        for s in g['live']:
            v = v_backup(g, src, pi, s, gamma)
            d = abs(v - V[s])
            if d > delta: delta = d
            V[s] = v
        hist.append(V[:]); deltas.append(delta)
        if delta < theta: break
    return {'history': hist, 'deltas': deltas, 'sweeps': len(deltas)}


def solve(A, b):
    """Gaussian elimination with partial pivoting (same steps as RLW.solve)."""
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = c
        for r in range(c + 1, n):
            if abs(M[r][c]) > abs(M[p][c]): p = r
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] = M[r][k] - f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def eval_exact(g, pi, gamma, exact=False):
    """V^pi by solving (I - gamma P) V = r over the live states (Fractions when exact=True: the reference check)."""
    L = g['live']; ix = {s: i for i, s in enumerate(L)}; n = len(L)
    cv = Fraction if exact else float
    A = [[cv(0)] * n for _ in range(n)]; b = [cv(0)] * n
    for s in L:
        i = ix[s]; A[i][i] = A[i][i] + 1
        for a in range(4):
            pa = pi[s][a]
            if pa == 0: continue
            for p, nx, rw, dn, _ in outcomes(g, s, a):
                w = (cv(pa) * cv(p)) if exact else pa * p
                b[i] = b[i] + w * cv(rw)
                if not dn and nx in ix:
                    A[i][ix[nx]] = A[i][ix[nx]] - w * cv(gamma)
    x = solve(A, b)
    V = [cv(0)] * g['n'] if exact else zeros(g)
    for s in L: V[s] = x[ix[s]]
    return V


def greedy(g, V, gamma, tol=1e-9):
    """Greedy policy, uniform over actions within tol of the best (ties drawn as several arrows). Also returns the Q table."""
    pi = {}; Q = {}
    for s in g['live']:
        q = [q_backup(g, V, s, a, gamma) for a in range(4)]
        best = q[0]
        for a in range(1, 4):
            if q[a] > best: best = q[a]
        ties = [a for a in range(4) if q[a] >= best - tol]
        pi[s] = [1.0 / len(ties) if a in ties else 0.0 for a in range(4)]
        Q[s] = q
    return pi, Q


def same_policy(g, p1, p2):
    return all(p1[s] == p2[s] for s in g['live'])


def policy_iteration(g, gamma, pi0=None):
    """From pi0 (default: the uniform random policy): evaluate exactly, improve greedily (ties kept); stop when the policy repeats.
    history: [{'V', 'pi'}] where pi is the greedy policy w.r.t. V; iterations = evaluations done (the last confirms no change)."""
    pi = pi0 or uniform(g); hist = []
    while True:
        V = eval_exact(g, pi, gamma)
        npi, _ = greedy(g, V, gamma)
        hist.append({'V': V, 'pi': npi})
        if same_policy(g, npi, pi) or len(hist) > 100:
            break
        pi = npi
    return {'history': hist, 'iterations': len(hist), 'V': hist[-1]['V'], 'pi': hist[-1]['pi']}


def value_iteration(g, gamma, theta=1e-10, max_sweeps=100000):
    """Synchronous value iteration from V = 0; history[k] = V after k sweeps; stops when the largest change is below theta."""
    V = zeros(g); hist = [V[:]]; deltas = []
    for k in range(max_sweeps):
        old = V[:]; delta = 0.0
        for s in g['live']:
            best = -INF
            for a in range(4):
                q = q_backup(g, old, s, a, gamma)
                if q > best: best = q
            d = abs(best - old[s])
            if d > delta: delta = d
            V[s] = best
        hist.append(V[:]); deltas.append(delta)
        if delta < theta: break
    pi, _ = greedy(g, V, gamma)
    return {'history': hist, 'deltas': deltas, 'sweeps': len(deltas), 'V': V, 'pi': pi}


# ---------------- episodes ----------------
def sample_action(probs, r):
    u = r(); c = 0.0
    for a in range(len(probs)):
        c = c + probs[a]
        if u < c: return a
    for a in range(len(probs) - 1, -1, -1):
        if probs[a] > 0: return a


def episode(g, pi, r, start=None, max_steps=1000):
    """One episode under policy table pi: {'s': [S0..ST], 'a': [A0..], 'r': [R1..], 'd': [direction taken], 'done'}.
    A deterministic policy uses no random numbers for its choices."""
    s = g['start'] if start is None else start
    S = [s]; A = []; R = []; D = []; done = False
    for t in range(max_steps):
        p = pi[s]
        a = p.index(1.0) if 1.0 in p else sample_action(p, r)
        n, rw, done, d, _ = step(g, s, a, r)
        A.append(a); R.append(rw); D.append(d); S.append(n); s = n
        if done: break
    return {'s': S, 'a': A, 'r': R, 'd': D, 'done': done}


def returns(ep, gamma):
    """G_t for every t, computed backwards: G_t = R_{t+1} + gamma G_{t+1}."""
    T = len(ep['r']); G = [0.0] * (T + 1)
    for t in range(T - 1, -1, -1):
        G[t] = ep['r'][t] + gamma * G[t + 1]
    return G[:T]


def mc_predict(g, eps, gamma, alpha, first_visit=False, V0=None):
    """Constant-alpha Monte Carlo: after each episode, V(S_t) <- V(S_t) + alpha (G_t - V(S_t)) for t = 0, 1, ... (every visit, or the first).
    history: per episode {'updates': [{t, s, G, old, new}], 'V'}."""
    V = V0[:] if V0 else zeros(g); hist = []
    for ep in eps:
        G = returns(ep, gamma); seen = set(); ups = []
        for t in range(len(G)):
            s = ep['s'][t]
            if first_visit and s in seen: continue
            seen.add(s); old = V[s]
            V[s] = old + alpha * (G[t] - old)
            ups.append({'t': t, 's': s, 'G': G[t], 'old': old, 'new': V[s]})
        hist.append({'updates': ups, 'V': V[:]})
    return {'history': hist, 'V': V}


def td0(g, eps, gamma, alpha, V0=None):
    """TD(0): after every step, V(S_t) <- V(S_t) + alpha (R_{t+1} + gamma V(S_{t+1}) - V(S_t)), V(terminal) = 0."""
    V = V0[:] if V0 else zeros(g); hist = []
    for ep in eps:
        ups = []; T = len(ep['r'])
        for t in range(T):
            s = ep['s'][t]; n = ep['s'][t + 1]; last = ep['done'] and t == T - 1
            target = ep['r'][t] + (0.0 if last else gamma * V[n])
            old = V[s]; V[s] = old + alpha * (target - old)
            ups.append({'t': t, 's': s, 'r': ep['r'][t], 'next': n, 'target': target, 'old': old, 'new': V[s]})
        hist.append({'updates': ups, 'V': V[:]})
    return {'history': hist, 'V': V}


def nstep_td(g, eps, n, gamma, alpha, V0=None):
    """n-step TD (Sutton and Barto 7.1), applied in time order: G_{t:t+n} = R_{t+1} + ... + gamma^{n-1} R_{t+n} + gamma^n V(S_{t+n})."""
    V = V0[:] if V0 else zeros(g); hist = []
    for ep in eps:
        T = len(ep['r']); ups = []
        for t in range(T):
            G = 0.0; gk = 1.0
            for i in range(t, min(t + n, T)):
                G = G + gk * ep['r'][i]; gk = gk * gamma
            if t + n < T or not ep['done']:      # bootstrap unless the episode ended inside the window
                G = G + gk * V[ep['s'][min(t + n, T)]]
            s = ep['s'][t]; old = V[s]; V[s] = old + alpha * (G - old)
            ups.append({'t': t, 's': s, 'target': G, 'old': old, 'new': V[s]})
        hist.append({'updates': ups, 'V': V[:]})
    return {'history': hist, 'V': V}


def lambda_returns(ep, V, gamma, lam):
    """The lambda-return G^lambda_t for every t with V fixed, by G^l_t = R_{t+1} + gamma ((1 - lam) V(S_{t+1}) + lam G^l_{t+1})."""
    T = len(ep['r']); out = [0.0] * T; nxt = 0.0
    for t in range(T - 1, -1, -1):
        last = ep['done'] and t == T - 1
        vn = 0.0 if last else V[ep['s'][t + 1]]
        if t == T - 1 and not last:
            nxt = vn       # a cut-off episode: bootstrap fully from the last state
        out[t] = ep['r'][t] + gamma * ((1 - lam) * vn + lam * nxt)
        nxt = out[t]
    return out


def offline_lambda(g, eps, gamma, lam, alpha, V0=None):
    """The offline lambda-return algorithm: targets computed with V at the episode's start, then applied in time order."""
    V = V0[:] if V0 else zeros(g); hist = []
    for ep in eps:
        Gl = lambda_returns(ep, V, gamma, lam); ups = []
        for t in range(len(Gl)):
            s = ep['s'][t]; old = V[s]; V[s] = old + alpha * (Gl[t] - old)
            ups.append({'t': t, 's': s, 'target': Gl[t], 'old': old, 'new': V[s]})
        hist.append({'updates': ups, 'V': V[:]})
    return {'history': hist, 'V': V}


# ---------------- control: SARSA, Expected SARSA, Q-learning ----------------
def eps_greedy(Qs, eps, r):
    """epsilon-greedy over the 4 values Qs: one uniform to decide; a random action, or the best with ties broken by a uniform."""
    if r() < eps:
        return int(r() * 4)
    best = Qs[0]; ties = [0]
    for a in range(1, 4):
        if Qs[a] > best: best = Qs[a]; ties = [a]
        elif Qs[a] == best: ties.append(a)
    return ties[0] if len(ties) == 1 else ties[int(r() * len(ties))]


def td_control(g, method, episodes, alpha, eps, gamma, seed, max_steps=10000, keep=False):
    """method: 'sarsa', 'expected_sarsa' or 'q'. Q starts at 0. Returns per-episode sum of rewards, steps and falls,
    and (keep=True) every episode's transitions and Q after it."""
    r = Rng(seed); Q = [[0.0] * 4 for _ in range(g['n'])]
    sums = []; lens = []; falls = []; eps_log = []
    for e in range(episodes):
        s = g['start']; a = eps_greedy(Q[s], eps, r); tot = 0; nf = 0; tr = []
        for t in range(max_steps):
            n, rw, done, d, fell = step(g, s, a, r)
            tot += rw; nf += 1 if fell else 0
            if done:
                target = rw; a2 = 0
            else:
                if method == 'sarsa':
                    a2 = eps_greedy(Q[n], eps, r)
                    target = rw + gamma * Q[n][a2]
                elif method == 'q':
                    m = Q[n][0]
                    for b in range(1, 4):
                        if Q[n][b] > m: m = Q[n][b]
                    target = rw + gamma * m
                    a2 = eps_greedy(Q[n], eps, r)
                else:
                    m = Q[n][0]; nt = 1
                    for b in range(1, 4):
                        if Q[n][b] > m: m = Q[n][b]; nt = 1
                        elif Q[n][b] == m: nt += 1
                    ex = 0.0
                    for b in range(4):
                        p = eps / 4 + ((1 - eps) / nt if Q[n][b] == m else 0.0)
                        ex = ex + p * Q[n][b]
                    target = rw + gamma * ex
                    a2 = eps_greedy(Q[n], eps, r)
            old = Q[s][a]; Q[s][a] = old + alpha * (target - old)
            if keep: tr.append([s, a, rw, n])
            if done: break
            s = n; a = a2
        sums.append(tot); lens.append(t + 1); falls.append(nf)
        if keep: eps_log.append({'steps': tr, 'Q': [q[:] for q in Q]})
    return {'Q': Q, 'sums': sums, 'lens': lens, 'falls': falls, 'episodes': eps_log}


def greedy_path(g, Q, max_steps=60):
    """Follow argmax Q (ties to the first of U, D, L, R) from the start without slipping; names of the cells visited."""
    s = g['start']; path = [cname(g, s)]
    for t in range(max_steps):
        a = 0
        for b in range(1, 4):
            if Q[s][b] > Q[s][a]: a = b
        n, rw, done, fell = result(g, s, a)
        path.append(cname(g, n) + ('!' if fell else ''))
        s = n
        if done: break
    return path


# ---------------- the doors (bandit) ----------------
DOORS = [0.4, 1.0, 0.7]


def bandit_run(means, steps, strategy, r_noise, r_act, eps=0.1, c=2.0, alpha=None, q0=0.0, sd=1.0):
    """One run. strategy: 'greedy', 'eps' or 'ucb'. alpha None: the incremental mean Q += (R - Q)/N; else constant alpha.
    Noise: one Gaussian per step from r_noise (shared by the doors: the reward of door k at step t is means[k] + sd z_t)."""
    k = len(means); Q = [q0] * k; N = [0] * k; acts = []; rews = []
    for t in range(1, steps + 1):
        z = gauss(r_noise)
        if strategy == 'ucb' and 0 in N:
            un = [a for a in range(k) if N[a] == 0]
            a = un[int(r_act() * len(un))] if len(un) > 1 else un[0]
        else:
            if strategy == 'eps' and r_act() < eps:
                a = int(r_act() * k)
            else:
                if strategy == 'ucb':
                    lt = ln(t); sc = [Q[b] + c * sqrt(lt / N[b]) for b in range(k)]
                else:
                    sc = Q
                best = sc[0]; ties = [0]
                for b in range(1, k):
                    if sc[b] > best: best = sc[b]; ties = [b]
                    elif sc[b] == best: ties.append(b)
                a = ties[0] if len(ties) == 1 else ties[int(r_act() * len(ties))]
        rw = means[a] + sd * z
        N[a] += 1
        Q[a] = Q[a] + ((rw - Q[a]) / N[a] if alpha is None else alpha * (rw - Q[a]))
        acts.append(a); rews.append(rw)
    return {'a': acts, 'r': rews, 'Q': Q, 'N': N}


def bandit_experiment(means, steps, runs, strategy, seed, **kw):
    """Average over runs: reward per step and fraction of runs on the best door per step."""
    best = 0
    for a in range(1, len(means)):
        if means[a] > means[best]: best = a
    avg = [0.0] * steps; opt = [0] * steps; stuck = 0
    for run in range(runs):
        o = bandit_run(means, steps, strategy, Rng(hs(seed, 1, run)), Rng(hs(seed, 2, run)), **kw)
        for t in range(steps):
            avg[t] = avg[t] + o['r'][t]
            if o['a'][t] == best: opt[t] += 1
        most = 0
        for a in range(1, len(means)):
            if o['N'][a] > o['N'][most]: most = a
        if most != best: stuck += 1
    for t in range(steps): avg[t] = avg[t] / runs
    return {'avg': avg, 'opt': opt, 'runs': runs, 'not_best_most': stuck}


# ---------------- the fog (stage 6) ----------------
def obs(g, s):
    """Which of the four sides (U D L R) are walls: e.g. 'UD' for B1 and D1."""
    return ''.join(ACT[d] for d in range(4) if move(g, s, d) == s)


def obs_policy(g, table):
    """table: {observation: 4 probabilities} -> a policy over the live states."""
    return {s: table[obs(g, s)] for s in g['live']}


def eval_from(g, pi, start, gamma=1.0):
    """V^pi(start), or -inf when from some reachable state the policy can never finish."""
    reach = {start}; stack = [start]
    while stack:
        s = stack.pop()
        for a in range(4):
            if pi[s][a] == 0: continue
            for p, n, rw, dn, _ in outcomes(g, s, a):
                if not dn and n not in reach: reach.add(n); stack.append(n)
    can = set(); changed = True
    while changed:
        changed = False
        for s in reach:
            if s in can: continue
            for a in range(4):
                if pi[s][a] == 0: continue
                if any(dn or n in can for p, n, rw, dn, _ in outcomes(g, s, a)):
                    can.add(s); changed = True; break
    if any(s not in can for s in reach):
        return -INF
    sub = dict(g); sub['live'] = sorted(reach)
    return eval_exact(sub, pi, gamma)[start]


# ---------------- the LLM bridge: routes as tokens ----------------
TOKENS = ['U', 'D', 'L', 'R', 'END']
MAX_TOKENS = 10


def walk_route(tokens, g=None):
    """Walk a route from A1 on the room's floor (walls stay put; reaching D4 does not stop the walk); stops at END.
    Reward 1 if the walk ends on D4, else 0, given once at the end."""
    g = g or stage1(); s = g['start']; cells = [cname(g, s)]
    for tk in tokens:
        if tk == 'END': break
        s = move(g, s, 'UDLR'.index(tk)); cells.append(cname(g, s))
    return {'cells': cells, 'reward': 1 if cname(g, s) == 'd4' else 0}


def route_policy(default, table=None):
    """A toy tabular policy over prefixes: table[prefix string] = 5 probabilities over U D L R END; others use default."""
    return {'default': default, 'table': table or {}}


def route_probs(pol, prefix):
    return pol['table'].get(' '.join(prefix), pol['default'])


def sample_route(pol, r):
    """Tokens until END or the 10-token cap; returns tokens and the log-probability of the route."""
    toks = []; lp = 0.0
    while len(toks) < MAX_TOKENS:
        p = route_probs(pol, toks); k = sample_action(p, r)
        lp = lp + ln(p[k]); toks.append(TOKENS[k])
        if TOKENS[k] == 'END': break
    return toks, lp


def group_adv(rewards):
    """GRPO advantages: (r - mean) / std over the group, population std (the existing RL pages' convention); 0 when std is 0."""
    G = len(rewards); m = 0.0
    for x in rewards: m = m + x
    m = m / G; v = 0.0
    for x in rewards: v = v + (x - m) * (x - m)
    sd = sqrt(v / G)
    return m, sd, [((x - m) / sd if sd > 0 else 0.0) for x in rewards]


def route_success(pol):
    """P(reward 1) under a prefix-independent policy, exactly, by dynamic programming over (cell, tokens used)."""
    g = stage1(); p = pol['default']; dist = {g['start']: 1.0}; win = 0.0
    for k in range(MAX_TOKENS):
        nd = {}
        for s in sorted(dist):
            pr = dist[s]
            if cname(g, s) == 'd4': win = win + pr * p[4]
            for a in range(4):
                n = move(g, s, a); nd[n] = nd.get(n, 0.0) + pr * p[a]
        dist = nd
    for s in sorted(dist):
        if cname(g, s) == 'd4': win = win + dist[s]
    return win


# ================= the canonical numbers =================
def names_v(g, V):
    return {cname(g, s): V[s] for s in range(g['n']) if s not in g['walls']}


def arrows(g, pi):
    return {cname(g, s): ''.join(ACT[a] for a in range(4) if pi[s][a] > 0) for s in g['live']}


def canonical():
    out = {'about': 'Written by world.py; checked by check_world.mjs against world.js. Cells: columns A.. left to right, rows 1.. top to bottom; actions U D L R.'}
    # ---- stage 1 ----
    g1 = stage1(); uni = uniform(g1)
    vstar = value_iteration(g1, 1.0)
    pe = policy_eval(g1, uni, 1.0, theta=1e-6)
    pe_ip = policy_eval(g1, uni, 1.0, in_place=True, theta=1e-6)
    vr_exact = eval_exact(g1, uni, 1.0, exact=True)
    vr = [float(x) for x in vr_exact]
    assert max(abs(a - b) for a, b in zip(vr, pe['history'][-1])) < 1e-4
    g09 = 0.0; gk = 1.0
    for k in range(6): g09 = g09 + gk * -1; gk = gk * 0.9
    qa1 = [q_backup(g1, vstar['V'], g1['start'], a, 1.0) for a in range(4)]
    a1 = g1['start']; nb = [move(g1, a1, a) for a in range(4)]
    out['stage1'] = {
        'rule': '4 x 4, start A1, goal D4 (terminal), -1 per move, deterministic',
        'V_opt': names_v(g1, vstar['V']),
        'V_random_by_sweep': {str(k): names_v(g1, pe['history'][k]) for k in (0, 1, 2, 3, 10)},
        'V_random': names_v(g1, vr),
        'V_random_exact_fraction': {cname(g1, s): str(vr_exact[s]) for s in g1['live']},
        'random_eval_sweeps_to_1e-6': {'synchronous': pe['sweeps'], 'in_place': pe_ip['sweeps']},
        'shortest_route_return': {'gamma_1': -6.0, 'gamma_0.9': g09},
        'Q_opt_A1': {ACT[a]: qa1[a] for a in range(4)},
        'opt_arrows': arrows(g1, vstar['pi']),
        'random_backup_A1': {'neighbours': {ACT[a]: cname(g1, nb[a]) for a in range(4)},
                             'value': v_backup(g1, vr, uni, a1, 1.0)},
    }
    # ---- stage 2 ----
    g2 = stage2()
    pi2 = policy_iteration(g2, 1.0)
    vi2 = value_iteration(g2, 1.0, theta=1e-6)
    pi1 = policy_iteration(g1, 1.0)
    vi1 = value_iteration(g1, 1.0, theta=1e-6)
    vr2 = eval_exact(g2, uniform(g2), 1.0)
    c3 = cidx(g2, 'c3'); bk = {}
    for a in range(4):
        bk[ACT[a]] = {'outcomes': [[p, cname(g2, n), rw, pi2['V'][n]] for p, n, rw, dn, _ in outcomes(g2, c3, a)],
                      'Q': q_backup(g2, pi2['V'], c3, a, 1.0)}

    def first_opt(hist, final):
        for k, V in enumerate(hist):
            p, _ = greedy(g_cur[0], V, 1.0)
            if same_policy(g_cur[0], p, final): return k
    def first_v(g, res):
        for k, h in enumerate(res['history']):
            if max(abs(h['V'][s] - res['V'][s]) for s in g['live']) < 1e-9: return k
    g_cur = [g1]; vi1_first = first_opt(vi1['history'], pi1['pi'])
    g_cur = [g2]; vi2_first = first_opt(vi2['history'], pi2['pi'])
    out['stage2'] = {
        'rule': 'stage 1, but a move goes the intended way with probability 0.8 and each perpendicular way with 0.1',
        'V_opt': names_v(g2, pi2['V']),
        'opt_arrows': arrows(g2, pi2['pi']),
        'V_random': names_v(g2, vr2),
        'bellman_backup_C3': {'actions': bk, 'V_opt_C3': pi2['V'][c3]},
        'counts': {
            'note': 'policy iteration from the uniform random policy, exact evaluation, greedy improvement keeping ties; iterations = evaluations, the last one confirming no change. Value iteration from V = 0, synchronous, until the largest change < 1e-6 (the count includes the sweep that saw it); first_greedy_optimal = sweeps after which the greedy policy is already the final one; policy_iteration_first_optimal = improvements after which the values of the policy are already optimal (later iterations only add tied actions).',
            'stage1': {'policy_iteration': pi1['iterations'], 'policy_iteration_first_optimal': first_v(g1, pi1), 'value_iteration_sweeps': vi1['sweeps'], 'value_iteration_first_greedy_optimal': vi1_first},
            'stage2': {'policy_iteration': pi2['iterations'], 'policy_iteration_first_optimal': first_v(g2, pi2), 'value_iteration_sweeps': vi2['sweeps'], 'value_iteration_first_greedy_optimal': vi2_first},
        },
    }
    # ---- stage 3 ----
    g3 = stage3()
    rtd = {s: (3 if s % 4 < 3 else 1) for s in g3['live']}      # right, then down in column D
    pol3 = det_policy(g3, rtd)
    true3 = eval_exact(g3, pol3, 1.0)
    r3 = Rng(2026); eps3 = [episode(g3, pol3, r3) for _ in range(5)]
    mc = mc_predict(g3, eps3, 1.0, 0.1); mcf = mc_predict(g3, eps3, 1.0, 0.1, first_visit=True)
    td = td0(g3, eps3, 1.0, 0.1); ns = nstep_td(g3, eps3, 2, 1.0, 0.1)
    lr = lambda_returns(eps3[0], true3, 1.0, 0.5)
    r3b = Rng(2027); eps100 = [episode(g3, pol3, r3b) for _ in range(100)]
    mc100 = mc_predict(g3, eps100, 1.0, 0.1); td100 = td0(g3, eps100, 1.0, 0.1)

    def rms(V):
        s2 = 0.0
        for s in g3['live']: s2 = s2 + (V[s] - true3[s]) * (V[s] - true3[s])
        return sqrt(s2 / len(g3['live']))

    def ups(h):
        return [[{k: (cname(g3, v) if k in ('s', 'next') else v) for k, v in u.items()} for u in e['updates']] for e in h]
    out['stage3'] = {
        'rule': 'stage 2 (slippery), model hidden; policy evaluated: right, then down in column D; gamma 1; alpha 0.1; V starts at 0',
        'seed': 2026,
        'V_true': names_v(g3, true3),
        'episodes': [{'cells': [cname(g3, s) for s in e['s']], 'actions': ''.join(ACT[a] for a in e['a']),
                      'went': ''.join(ACT[d] for d in e['d']), 'rewards': e['r']} for e in eps3],
        'mc_every_visit': {'updates': ups(mc['history']), 'V_after': [names_v(g3, e['V']) for e in mc['history']]},
        'mc_first_visit_V_after_5': names_v(g3, mcf['V']),
        'td0': {'updates': ups(td['history']), 'V_after': [names_v(g3, e['V']) for e in td['history']]},
        'nstep2_V_after_5': names_v(g3, ns['V']),
        'lambda_return_ep1_lambda0.5_V_true': lr,
        'after_100': {'seed': 2027, 'mc_V': names_v(g3, mc100['V']), 'td_V': names_v(g3, td100['V']),
                      'mc_rms': rms(mc100['V']), 'td_rms': rms(td100['V'])},
    }
    # ---- stage 4 ----
    g4 = stage4(); RUNS4 = 100; EP4 = 500; AL4 = 0.5
    s4 = {}
    for m in ('sarsa', 'q', 'expected_sarsa'):
        curve = [0.0] * EP4; paths = {}; rows = {}; last = 0.0; allm = 0.0; falls = 0
        for run in range(RUNS4):
            o = td_control(g4, m, EP4, AL4, 0.1, 1.0, hs(4, 1, run))
            for e in range(EP4): curve[e] = curve[e] + o['sums'][e]
            p = ' '.join(greedy_path(g4, o['Q'])); paths[p] = paths.get(p, 0) + 1
            for e in range(EP4 - 100, EP4): falls += o['falls'][e]
            gp = greedy_path(g4, o['Q'])
            row = 'loops' if gp[-1] != 'f4' else 'row ' + next(c[1] for c in gp if c[0] == 'd')
            rows[row] = rows.get(row, 0) + 1
        for e in range(EP4): curve[e] = curve[e] / RUNS4
        for e in range(EP4): allm = allm + curve[e]
        for e in range(EP4 - 100, EP4): last = last + curve[e]
        blocks = []
        for b in range(0, EP4, 10):
            x = 0.0
            for e in range(b, b + 10): x = x + curve[e]
            blocks.append(x / 10)
        s4[m] = {'mean_sum_rewards_all_500': allm / EP4, 'mean_sum_rewards_last_100': last / 100,
                 'falls_per_episode_last_100': falls / (100 * RUNS4),
                 'greedy_paths': dict(sorted(paths.items(), key=lambda kv: (-kv[1], kv[0]))),
                 'path_most_common': sorted(paths.items(), key=lambda kv: (-kv[1], kv[0]))[0][0].split(' '),
                 'greedy_path_row_at_column_D': rows,
                 'curve_blocks_of_10': blocks}
    out['stage4'] = {'rule': '6 x 4, start A4, goal F4, cliff B4-E4 (-100, back to A4, the episode goes on), -1 per move, deterministic',
                     'settings': {'epsilon': 0.1, 'alpha': AL4, 'gamma': 1.0, 'episodes': EP4, 'runs': RUNS4, 'seed_of_run': 'hs(4, 1, run)', 'Q0': 0},
                     'path_lengths': {'edge (row 3)': 7, 'row 2': 9, 'row 1': 11},
                     **s4}
    # Sutton and Barto Example 6.6 on its own 12 x 4 grid, as a check of the engine (alpha 0.5 is not stated in the book)
    g12 = stage4(12); bc = {}
    for m in ('sarsa', 'q', 'expected_sarsa'):
        first = 0.0; late = 0.0
        for run in range(50):
            o = td_control(g12, m, 500, 0.5, 0.1, 1.0, hs(12, 1, run))
            for e in range(100): first = first + o['sums'][e]
            for e in range(100, 500): late = late + o['sums'][e]
        bc[m] = {'mean_first_100': first / (50 * 100), 'mean_101_500': late / (50 * 400)}
    out['book_check_cliff_12x4'] = {'settings': 'alpha 0.5, epsilon 0.1, 500 episodes, 50 runs, seed hs(12, 1, run)', **bc}
    # ---- the doors ----
    RUNS = 2000; STEPS = 1000; dr = {}
    for nm, st, kw in (('greedy', 'greedy', {}), ('epsilon_0.1', 'eps', {'eps': 0.1}), ('ucb_c2', 'ucb', {'c': 2.0})):
        o = bandit_experiment(DOORS, STEPS, RUNS, st, 1, **kw)
        tot = 0.0; ot = 0; last = 0.0
        for t in range(STEPS): tot = tot + o['avg'][t]; ot += o['opt'][t]
        for t in range(STEPS - 100, STEPS): last = last + o['avg'][t]
        bl = []; bo = []
        for b in range(0, STEPS, 50):
            x = 0.0; y = 0
            for t in range(b, b + 50): x = x + o['avg'][t]; y += o['opt'][t]
            bl.append(x / 50); bo.append(y / (50 * RUNS))
        dr[nm] = {'mean_reward_per_step': tot / STEPS, 'mean_reward_last_100': last / 100,
                  'percent_best_door': 100 * ot / (STEPS * RUNS), 'percent_best_at_step_1000': 100 * o['opt'][-1] / RUNS,
                  'runs_most_pulled_not_best': o['not_best_most'], 'reward_blocks_of_50': bl, 'best_frac_blocks_of_50': bo}
    out['doors'] = {'means': DOORS, 'sd': 1.0, 'best_door': 2,
                    'settings': {'steps': STEPS, 'runs': RUNS, 'Q0': 0, 'estimate': 'incremental mean', 'noise': 'one Gaussian per step, rng hs(1, 1, run); choices rng hs(1, 2, run)'},
                    **dr}
    # ---- stage 5 ----
    g5 = stage5(); v5 = value_iteration(g5, 1.0)
    out['stage5'] = {'rule': '20 x 20, start A1, goal T20, walls F1-F15, K6-K20, P1-P15; -1 per move', 'cells': len(g5['live']) + 1,
                     'V_opt_A1': v5['V'][g5['start']], 'xy_A1': list(xy(g5, 0)), 'xy_T20': list(xy(g5, 399))}
    # ---- stage 6 ----
    g6 = stage6(); A = g6['start']; E = cidx(g6, 'e1'); O = sorted(set(obs(g6, s) for s in g6['live']))
    best_det = None; det_list = []
    import itertools
    for combo in itertools.product(range(4), repeat=len(O)):
        tab = {o: [1.0 if a == combo[i] else 0.0 for a in range(4)] for i, o in enumerate(O)}
        pi = obs_policy(g6, tab); va = eval_from(g6, pi, A); ve = eval_from(g6, pi, E)
        avg = (va + ve) / 2 if va > -INF and ve > -INF else -INF
        key = {o: ACT[combo[i]] for i, o in enumerate(O)}
        if best_det is None or avg > best_det[0]: best_det = (avg, key, va, ve)
    scan = []
    for k in range(1, 100):
        p = k / 100
        tab = {'UL': [0.0, 0.0, 0.0, 1.0], 'UR': [0.0, 0.0, 1.0, 0.0], 'U': [0.0, 1.0, 0.0, 0.0], 'UD': [0.0, 0.0, 1 - p, p]}
        pi = obs_policy(g6, tab); va = eval_from(g6, pi, A); ve = eval_from(g6, pi, E)
        scan.append([p, va, ve, (va + ve) / 2])
    bs = scan[0]
    for x in scan:
        if x[3] > bs[3]: bs = x
    out['stage6'] = {'rule': 'top row A1-E1; A2 and E2 pits (-10, end), C2 goal (+10, end), B2 and D2 walls; -1 per other move; gamma 1; the episode starts in A1 or E1 (probability 1/2 each); the agent sees only which sides are walls',
                     'observations': {cname(g6, s): obs(g6, s) for s in g6['live']},
                     'best_deterministic': {'value': best_det[0], 'actions': best_det[1], 'V_A1': best_det[2], 'V_E1': best_det[3]},
                     'deterministic_never_ends': 'every deterministic policy that never steps into a pit from E1 or A1 loops forever from one corner (value -infinity)',
                     'best_stochastic': {'p_right_in_UD': bs[0], 'value': bs[3], 'V_A1': bs[1], 'V_E1': bs[2],
                                         'others': 'UL (A1): R, U (C1): D, UR (E1): L', 'scan': 'p = 0.01 .. 0.99 by 0.01'},
                     'scan_points': {str(x[0]): x[3] for x in scan if x[0] in (0.1, 0.25, 0.5, 0.75, 0.9)}}
    # ---- the LLM bridge ----
    toy = route_policy([0.1, 0.3, 0.1, 0.3, 0.2])
    short = ['R', 'R', 'R', 'D', 'D', 'D', 'END']
    seed = 1
    while True:
        r = Rng(hs(8, 1, seed)); grp = [sample_route(toy, r) for _ in range(4)]
        rw = [walk_route(t)['reward'] for t, _ in grp]
        if 0 < sum(rw) < 4: break
        seed += 1
    m, sd, adv = group_adv(rw)
    out['bridge'] = {'rule': 'tokens U D L R END, at most 10; walked from A1 on the room (walls stay put; reaching D4 does not stop the walk); reward 1 if the walk ends on D4, else 0, once at the end; gamma 1',
                     'shortest_route': short, 'shortest_route_cells': walk_route(short)['cells'], 'shortest_route_reward': walk_route(short)['reward'],
                     'toy_policy': {'U': 0.1, 'D': 0.3, 'L': 0.1, 'R': 0.3, 'END': 0.2, 'note': 'the same at every prefix'},
                     'toy_policy_success_probability': route_success(toy),
                     'group': {'seed': 'hs(8, 1, %d): the first seed from 1 whose group of 4 has mixed rewards' % seed,
                               'routes': [' '.join(t) for t, _ in grp], 'logprobs': [lp for _, lp in grp],
                               'cells': [walk_route(t)['cells'] for t, _ in grp], 'rewards': rw,
                               'mean': m, 'std': sd, 'advantages': adv},
                     'grpo_1000': group_adv([1, 0, 0, 0])[2]}
    # ---- small checks of the functions the numbers above do not use ----
    tq = td_control(g4, 'q', 3, 0.5, 0.1, 1.0, 7, keep=True)
    rt = route_policy([0.1, 0.3, 0.1, 0.3, 0.2], {'': [0.0, 0.0, 0.0, 1.0, 0.0], 'R': [0.0, 0.5, 0.0, 0.5, 0.0]})
    rr = Rng(99)
    out['engine_checks'] = {
        'offline_lambda0.5_stage3_V_after_5': names_v(g3, offline_lambda(g3, eps3, 1.0, 0.5, 0.1)['V']),
        'in_place_random_V_sweep_3': names_v(g1, pe_ip['history'][3]),
        'bandit_eps_constant_alpha_0.1_run0_Q': bandit_run(DOORS, 1000, 'eps', Rng(hs(1, 1, 0)), Rng(hs(1, 2, 0)), alpha=0.1)['Q'],
        'route_table_policy_samples': [' '.join(sample_route(rt, rr)[0]) for _ in range(3)],
        'q_keep_seed7': {'steps_per_episode': [len(e['steps']) for e in tq['episodes']], 'lens': tq['lens'],
                         'first_transition': tq['episodes'][0]['steps'][0], 'Q_A3_after_3': tq['episodes'][2]['Q'][cidx(g4, 'a3')]},
    }
    return out


if __name__ == '__main__':
    out = canonical()
    with open(os.path.join(HERE, 'numbers.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('wrote numbers.json')
