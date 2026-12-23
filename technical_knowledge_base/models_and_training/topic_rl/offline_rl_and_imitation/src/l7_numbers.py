"""Lesson 7 (Offline RL and imitation): every number of the lesson in the Reading tab, on the course's cliff (stage 4).

Uses the course's world engine (../../src/world/world.py): the cliff, its rules, the seeded random numbers (mulberry32, hs),
episodes, exact policy evaluation. Writes l7_numbers.json (read by check_numbers.py) and parts/40_js_l7_0data.js (window.L7, the
lesson's figures).

usage (from this folder):  python3 l7_numbers.py      (about 10 s)

What it computes, in the lesson's order:
 1. The expert: the policy "keep one row away from the edge" (row 2), its 10 demonstrations (log 1), the cells they cover.
 2. Behaviour cloning with a table: the logged move in each cell the log shows; nothing in the others.
 3. The clone as run: the logged move with probability 0.9 (an error rate of 0.1 in the cells it has data for), a uniform pick in the
    cells it has none. Exact values (linear solve), falls, moves, time in cells without data; one sampled walk.
 4. DAgger: three rounds of 5 walks of the current clone, each visited cell labelled by the expert.
 5. Log 2: 50 walks of a careless walker (the expert's move with probability 0.7, else a uniform pick of the four), with rewards.
    Q-learning on the log (passes over the logged moves, alpha 0.5, Q starting at 0) until nothing changes.
 6. The same with the max restricted to the moves the log tried (a policy constraint), tabular CQL and tabular IQL.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src', 'world'))
from world import Rng, hs, stage4, cidx, cname, det_policy, eval_exact, episode, result, solve  # noqa: E402

g = stage4()
U, D, L, R = 0, 1, 2, 3
MV = 'UDLR'
C = lambda n: cidx(g, n)
N = lambda i: cname(g, i)
START = g['start']


def r6(x):
    return None if x is None else float('%.6g' % x)


# ---------- 1. the expert and its demonstrations ----------
def expert_moves():
    E = {}
    for s in g['live']:
        n = N(s); col, row = n[0], int(n[1:])
        if n == 'a4': E[s] = U
        elif col == 'f': E[s] = D
        elif row == 3: E[s] = U
        elif row == 2: E[s] = R
        else: E[s] = D
    return E


E = expert_moves()
piE = det_policy(g, E)
VE = eval_exact(g, piE, 1.0)
N_DEMO = 10
demos = [episode(g, piE, Rng(hs(70, 0, i))) for i in range(N_DEMO)]   # deterministic: the seed is never used
demo_pairs = [(s, a) for ep in demos for s, a in zip(ep['s'][:-1], ep['a'])]
covered = sorted(set(s for s, a in demo_pairs))
labels1 = {s: E[s] for s in covered}


# ---------- generic exact expectations under a stochastic policy ----------
def expect(pi, per_move):
    """Expected sum over a walk from each live cell of per_move(s, a, next, reward, fell); pi: {s: [p U, D, L, R]}."""
    Lv = g['live']; ix = {s: i for i, s in enumerate(Lv)}; n = len(Lv)
    A = [[0.0] * n for _ in range(n)]; b = [0.0] * n
    for s in Lv:
        i = ix[s]; A[i][i] += 1
        for a in range(4):
            p = pi[s][a]
            if p == 0: continue
            nx, rw, dn, fell = result(g, s, a)
            b[i] += p * per_move(s, a, nx, rw, fell)
            if not dn: A[i][ix[nx]] -= p
    x = solve(A, b)
    return {s: x[ix[s]] for s in Lv}


def reach_prob(pi, target_set):
    """Probability, from each live cell, of ever stepping into target_set (cells) before reaching the goal."""
    Lv = [s for s in g['live'] if s not in target_set]; ix = {s: i for i, s in enumerate(Lv)}; n = len(Lv)
    A = [[0.0] * n for _ in range(n)]; b = [0.0] * n
    for s in Lv:
        i = ix[s]; A[i][i] += 1
        for a in range(4):
            p = pi[s][a]
            if p == 0: continue
            nx, rw, dn, fell = result(g, s, a)
            if nx in target_set: b[i] += p
            elif not dn: A[i][ix[nx]] -= p
    x = solve(A, b)
    return {s: x[ix[s]] for s in Lv}


def fall_prob(pi):
    """Probability, from each live cell, of falling at least once before reaching the goal."""
    Lv = g['live']; ix = {s: i for i, s in enumerate(Lv)}; n = len(Lv)
    A = [[0.0] * n for _ in range(n)]; b = [0.0] * n
    for s in Lv:
        i = ix[s]; A[i][i] += 1
        for a in range(4):
            p = pi[s][a]
            if p == 0: continue
            nx, rw, dn, fell = result(g, s, a)
            if fell: b[i] += p
            elif not dn: A[i][ix[nx]] -= p
    x = solve(A, b)
    return {s: x[ix[s]] for s in Lv}


EPS = 0.1


def clone(labels, eps=EPS):
    """The clone as run: in a cell with a label, that move with probability 1 - eps and each other move eps/3; elsewhere uniform."""
    return {s: ([1 - eps if a == labels[s] else eps / 3 for a in range(4)] if s in labels else [0.25] * 4) for s in g['live']}


def clone_stats(labels):
    pi = clone(labels)
    V = eval_exact(g, pi, 1.0)
    falls = expect(pi, lambda s, a, nx, rw, fell: 1.0 if fell else 0.0)
    moves = expect(pi, lambda s, a, nx, rw, fell: 1.0)
    nodata = expect(pi, lambda s, a, nx, rw, fell: 0.0 if s in labels else 1.0)
    out = {'V_start': V[START], 'falls': falls[START], 'moves': moves[START], 'moves_no_data': nodata[START],
           'p_fall': fall_prob(pi)[START]}
    unl = set(g['live']) - set(labels)
    out['p_leave'] = reach_prob(pi, unl)[START] if unl else 0.0
    return out, pi


bc_stats, pi_bc = clone_stats(labels1)
all_stats, _ = clone_stats(E)          # the same error rate, with a label in every cell
# checks of the decomposition of the clone's return: -1 per move, -100 instead of -1 for a fall
assert abs(bc_stats['V_start'] - (-(bc_stats['moves'] - bc_stats['falls']) - 100 * bc_stats['falls'])) < 1e-6

# one sampled walk of the clone that leaves the data and falls (the first such seed)
walk_seed = None
for i in range(1000):
    ep = episode(g, pi_bc, Rng(hs(72, 1, i)), max_steps=400)
    S = ep['s']; fell_at = [t for t in range(len(ep['a'])) if ep['r'][t] == -100]
    left = [t for t in range(len(S)) if S[t] not in labels1 and S[t] in g['live']]
    if fell_at and left and len(ep['a']) <= 22 and len(fell_at) == 1:
        walk_seed = i; break
wk = episode(g, pi_bc, Rng(hs(72, 1, walk_seed)), max_steps=400)
walk = {'seed_index': walk_seed, 'cells': [N(s) for s in wk['s']], 'moves': [MV[a] for a in wk['a']], 'rewards': wk['r'],
        'return': sum(wk['r']), 'on_data': [s in labels1 for s in wk['s'][:-1]],
        'expert_move': [MV[E[s]] for s in wk['s'][:-1]]}

# sampled check of the exact numbers: 10,000 walks
NS = 10000; tot = 0.0; nf = 0
for i in range(NS):
    ep = episode(g, pi_bc, Rng(hs(73, 1, i)), max_steps=100000)
    tot += sum(ep['r']); nf += 1 if -100 in ep['r'] else 0
bc_sampled = {'walks': NS, 'mean_return': tot / NS, 'share_with_a_fall': nf / NS}

# ---------- 4. DAgger ----------
K_ROLL = 5; ROUNDS = 3
dag = []; labels = dict(labels1)
for rd in range(1, ROUNDS + 1):
    st, pi = clone_stats(labels)
    rolls = [episode(g, pi, Rng(hs(74, rd, k)), max_steps=400) for k in range(K_ROLL)]
    visited = sorted(set(s for ep in rolls for s in ep['s'] if s in g['live']))
    new = [s for s in visited if s not in labels]
    dag.append({'round': rd, 'cells_labelled': len(labels), 'labelled': sorted(N(s) for s in labels), **{k: r6(v) for k, v in st.items()},
                'rollout_returns': [sum(ep['r']) for ep in rolls], 'rollout_lens': [len(ep['a']) for ep in rolls],
                'visited': [N(s) for s in visited], 'new_cells': [N(s) for s in new],
                'new_labels': {N(s): MV[E[s]] for s in new}})
    for s in new: labels[s] = E[s]
st, _ = clone_stats(labels)
dag.append({'round': ROUNDS + 1, 'cells_labelled': len(labels), 'labelled': sorted(N(s) for s in labels), **{k: r6(v) for k, v in st.items()}})

# ---------- 5. log 2: the careless walker, with rewards ----------
EPS_B = 0.3
pib = {s: [(1 - EPS_B) + EPS_B / 4 if a == E[s] else EPS_B / 4 for a in range(4)] for s in g['live']}
Vb = eval_exact(g, pib, 1.0)
N_LOG = 50
rng = Rng(hs(7, 1, 1))
log2 = [episode(g, pib, rng, max_steps=100000) for _ in range(N_LOG)]
trans = []; cnt = {}
for ep in log2:
    T = len(ep['a'])
    for t in range(T):
        s, a, rw, nx = ep['s'][t], ep['a'][t], ep['r'][t], ep['s'][t + 1]
        done = (t == T - 1) and ep['done']
        trans.append((s, a, rw, nx, done))
        cnt.setdefault(s, [0, 0, 0, 0]); cnt[s][a] += 1
rets = [sum(ep['r']) for ep in log2]
visits = {}
for ep in log2:
    for s in ep['s'][:-1]: visits[N(s)] = visits.get(N(s), 0) + 1
tried = {s: [a for a in range(4) if cnt.get(s, [0] * 4)[a] > 0] for s in g['live']}
untried = [N(s) + ' ' + MV[a] for s in g['live'] for a in range(4) if a not in tried[s]]
EDGE = [('a4', U), ('a3', R), ('b3', R), ('c3', R), ('d3', R), ('e3', R), ('f3', D)]
pieces = []
for c, a in EDGE:
    nwalks = sum(1 for ep in log2 if any(N(s) == c and aa == a for s, aa in zip(ep['s'][:-1], ep['a'])))
    pieces.append({'cell': c, 'move': MV[a], 'times': cnt.get(C(c), [0] * 4)[a], 'walks': nwalks})
# the walks that hold the edge path's rare moves (right from a3 to e3): the prose says they come from five different walks
edge_walks = sum(1 for ep in log2 if any((N(s), aa) in EDGE[1:6] for s, aa in zip(ep['s'][:-1], ep['a'])))
whole_edge = sum(1 for ep in log2 if [N(s) for s in ep['s']][-8:] == ['a4', 'a3', 'b3', 'c3', 'd3', 'e3', 'f3', 'f4'])


def q_offline(mode, alpha=0.5, tol=1e-9, max_passes=100000, cql_alpha=0.0, passes=None, q0=0.0):
    """Q-learning on the fixed log: pass over the logged moves in log order, Q(s,a) += alpha (target - Q(s,a)).
    mode 'naive': target r + max over all four moves; 'constrained': max over the moves the log tried in the next cell;
    'cql': naive target plus CQL's penalty (push every move of s down by its softmax share, push the logged move up)."""
    Q = [[q0] * 4 for _ in range(g['n'])]
    for p in range(passes or max_passes):
        delta = 0.0
        for (s, a, rw, nx, done) in trans:
            if done: tgt = rw
            else:
                acts = tried[nx] if mode == 'constrained' else range(4)
                tgt = rw + max(Q[nx][b] for b in acts)
            old = Q[s][a]; Q[s][a] = old + alpha * (tgt - old)
            if mode == 'cql':
                m = max(Q[s]); ex = [math.exp(q - m) for q in Q[s]]; Z = sum(ex)
                for b in range(4): Q[s][b] -= alpha * cql_alpha * (ex[b] / Z - (1.0 if b == a else 0.0))
            delta = max(delta, abs(Q[s][a] - old))
        if passes is None and delta < tol: break
    return Q, p + 1


def greedy_walk(Q, restrict=False, maxs=40):
    s = START; cells = [N(s)]; ret = 0; loops = False; seen = set()
    for t in range(maxs):
        acts = tried[s] if restrict else range(4)
        a = max(acts, key=lambda b: (Q[s][b], -b))
        if (s, a) in seen: loops = True; break
        seen.add((s, a))
        nx, rw, dn, fell = result(g, s, a); ret += rw; cells.append(N(nx) + ('!' if fell else '')); s = nx
        if dn: break
    return {'cells': cells, 'return': None if loops else ret, 'loops': loops}


def qtab(Q):
    return {N(s): [r6(q) for q in Q[s]] for s in g['live']}


Qn, passes_n = q_offline('naive')
Qc, passes_c = q_offline('constrained')
Qlow, passes_low = q_offline('naive', q0=-1000.0)   # section 6's aside: plain Q-learning started at -1000, so untried moves lose every max
CQL_PASSES = 3000
Qcql = {al: q_offline('cql', cql_alpha=al, passes=CQL_PASSES)[0] for al in (0.1, 1.0)}
Qcql_long = q_offline('cql', cql_alpha=0.1, passes=2 * CQL_PASSES)[0]


def expectile(xs, ws, tau):
    lo, hi = min(xs), max(xs)
    for _ in range(200):
        v = (lo + hi) / 2
        gsum = sum(w * (tau if x > v else 1 - tau) * (x - v) for x, w in zip(xs, ws))
        if gsum > 0: lo = v
        else: hi = v
    return (lo + hi) / 2


def iql(tau, passes=500):
    """Tabular IQL on the log: V(s) = the tau-expectile of Q(s, a) over the logged moves of s (weighted by how often each was logged);
    Q(s, a) = r + V(next) for each logged move (the cliff is deterministic, so every logged copy of a move has the same target)."""
    Q = [[0.0] * 4 for _ in range(g['n'])]; V = [0.0] * g['n']
    for p in range(passes):
        for s in cnt:
            acts = tried[s]; V[s] = expectile([Q[s][a] for a in acts], [cnt[s][a] for a in acts], tau)
        nq = [q[:] for q in Q]
        for (s, a, rw, nx, done) in trans: nq[s][a] = rw if done else rw + V[nx]
        Q = nq
    return Q, V


IQL = {tau: iql(tau) for tau in (0.5, 0.7, 0.9, 0.99)}


def walk_value(w):
    return w['return']


out = {
    'stage': 'the cliff (stage 4): 6 x 4, start a4, goal f4, cliff b4 to e4 (-100 and back to a4, the walk goes on), -1 per other move, no slipping, gamma 1',
    'expert': {'moves': {N(s): MV[E[s]] for s in g['live']}, 'V_start': VE[START], 'path': demos[0] and [N(s) for s in demos[0]['s']]},
    'log1': {'walks': N_DEMO, 'pairs': len(demo_pairs), 'cells': [N(s) for s in covered], 'n_cells': len(covered), 'live_cells': len(g['live'])},
    'bc': {'eps': EPS, 'labels': {N(s): MV[a] for s, a in labels1.items()}, **{k: r6(v) for k, v in bc_stats.items()},
           'all_cells_labelled': {k: r6(v) for k, v in all_stats.items()}, 'walk': walk, 'sampled': {k: r6(v) for k, v in bc_sampled.items()}},
    'dagger': {'walks_per_round': K_ROLL, 'rounds': dag},
    'log2': {'eps': EPS_B, 'walks': N_LOG, 'seed': 'hs(7, 1, 1)', 'V_logger': Vb[START], 'mean_return': sum(rets) / N_LOG,
             'best_return': max(rets), 'worst_return': min(rets), 'n_best': rets.count(max(rets)), 'returns': rets,
             'moves': len(trans), 'falls': sum(1 for t in trans if t[2] == -100),
             'pairs_tried': sum(len(v) for v in tried.values()), 'pairs_all': 4 * len(g['live']), 'untried': untried,
             'counts': {N(s): cnt[s] for s in cnt}, 'visits': visits, 'edge_pieces': pieces, 'walks_with_whole_edge_path': whole_edge, 'walks_with_edge_moves': edge_walks},
    'naive': {'alpha': 0.5, 'passes': passes_n, 'Q': qtab(Qn), 'walk': greedy_walk(Qn), 'believed_start': max(Qn[START])},
    'constrained': {'passes': passes_c, 'Q': qtab(Qc), 'walk': greedy_walk(Qc, restrict=True), 'believed_start': max(Qc[START][a] for a in tried[START])},
    'cql': {'passes': CQL_PASSES, 'lr': 0.5,
            'runs': {str(al): {'Q': qtab(Q), 'walk': greedy_walk(Q), 'believed_start': max(Q[START])} for al, Q in Qcql.items()},
            'b3_left_after_twice_the_passes': Qcql_long[C('b3')][L], 'walk_after_twice_the_passes': greedy_walk(Qcql_long)},
    'iql': {str(t): {'V': {N(s): r6(v[s]) for s in cnt}, 'Q': qtab(q), 'walk': greedy_walk(q, restrict=True)} for t, (q, v) in IQL.items()},
}
# BC on log 2 (copy the careless walker by its counts; uniform where the log has nothing)
pi_bc2 = {s: ([c / sum(cnt[s]) for c in cnt[s]] if s in cnt else [0.25] * 4) for s in g['live']}
out['naive_low_start'] = {'q0': -1000.0, 'passes': passes_low, 'walk': greedy_walk(Qlow), 'believed_start': max(Qlow[START])}
out['bc_log2'] = {'V_start': eval_exact(g, pi_bc2, 1.0)[START]}
q9 = IQL[0.9][0][C('a3')]; c3 = cnt[C('a3')]
out['iql_a3_mean'] = sum(q9[a] * c3[a] for a in range(4)) / sum(c3)   # the plain (count-weighted) average of a3's logged values

with open(os.path.join(HERE, 'l7_numbers.json'), 'w') as f:
    json.dump(out, f, indent=1, sort_keys=True)
with open(os.path.join(HERE, 'parts', '40_js_l7_0data.js'), 'w') as f:
    f.write('// written by src/l7_numbers.py from the course world engine; do not edit by hand\nwindow.L7=' + json.dumps(out, sort_keys=True, separators=(',', ':')) + ';\n')

# a short report
print('expert V', VE[START], 'demo cells', len(covered), [N(s) for s in covered])
print('BC', {k: round(v, 3) for k, v in bc_stats.items()}, 'sampled', bc_sampled)
print('all labelled', {k: round(v, 3) for k, v in all_stats.items()})
print('walk seed', walk_seed, ' '.join(walk['cells']), walk['return'])
for d in dag: print('DAgger', d['round'], d['cells_labelled'], round(d['V_start'], 3), round(d['falls'], 3), d.get('new_cells'), d.get('rollout_returns'))
print('logger V', Vb[START], 'log mean', sum(rets) / N_LOG, 'best', max(rets), 'n best', rets.count(max(rets)), 'moves', len(trans), 'untried', len(untried), untried)
print('pieces', pieces, 'whole', whole_edge)
print('naive', passes_n, out['naive']['walk'], max(Qn[START]))
print('constrained', passes_c, out['constrained']['walk'])
for al in Qcql: print('cql', al, out['cql']['runs'][str(al)]['walk'], [round(x, 2) for x in Qcql[al][C('b3')]], [round(x, 2) for x in Qcql[al][C('a3')]])
print('cql b3 L after 2x', Qcql_long[C('b3')][L])
for t in IQL: print('iql', t, out['iql'][str(t)]['walk'], round(IQL[t][1][C('a3')], 3), round(IQL[t][1][C('b3')], 3), [round(x, 2) for x in IQL[t][0][C('a3')]])
print('bc log2', out['bc_log2'])


# ---- review round 1 (2026-12-16): CQL's dial, its sinking untried value, where the counts enter at a3, IQL at tau 0.5 ----
Qcql_small = {al: q_offline('cql', cql_alpha=al, passes=CQL_PASSES)[0] for al in (0.001, 0.003, 0.01, 0.03)}
Qcql_4x = q_offline('cql', cql_alpha=0.1, passes=4 * CQL_PASSES)[0]
Q01 = Qcql[0.1]
tried_change = max(abs(Qcql_long[s][a] - Q01[s][a]) for s in cnt for a in tried[s])
qa3 = Q01[C('a3')]; m3 = max(qa3); ex3 = [math.exp(q - m3) for q in qa3]; sh3 = [e / sum(ex3) for e in ex3]
out['cql_review'] = {
    'small_alpha_walks': {str(al): greedy_walk(Q) for al, Q in Qcql_small.items()},
    'small_alpha_a3': {str(al): [r6(q) for q in Q[C('a3')]] for al, Q in Qcql_small.items()},
    'b3_left_after_4x_passes': Qcql_4x[C('b3')][L], 'walk_after_4x_passes': greedy_walk(Qcql_4x),
    'largest_change_of_a_tried_value_3000_to_6000': tried_change,
    'a3_Q': [r6(q) for q in qa3], 'a3_softmax_share': [r6(x) for x in sh3], 'a3_counts': cnt[C('a3')], 'a3_visits': sum(cnt[C('a3')]),
    'a3_log_share': [r6(c / sum(cnt[C('a3')])) for c in cnt[C('a3')]],
    'b3_Q': [r6(q) for q in Q01[C('b3')]],
}


# ---- 2026-12-23: one more pass of CQL (alpha 0.1) after the 3,000, followed at a3: each logged right, and right's total rise and fall over the pass ----
def cql_pass(Q, s0, a0, al=0.1, alpha=0.5):
    Q = [list(q) for q in Q]; n = 0; rise = fall = 0.0; seen = []
    for (s, a, rw, nx, done) in trans:
        before = list(Q[s0]); tgt = rw + (0 if done else max(Q[nx])); Q[s][a] += alpha * (tgt - Q[s][a]); mid = list(Q[s0])
        sh = lambda q: [math.exp(x - max(q)) / sum(math.exp(y - max(q)) for y in q) for x in q]
        p = sh(Q[s])
        for b in range(4): Q[s][b] -= alpha * al * (p[b] - (b == a))
        if s != s0: continue
        n += 1; d = Q[s0][a0] - before[a0]; rise += max(d, 0); fall += min(d, 0)
        if a == a0: seen.append({'visit': n, 'before': [r6(x) for x in before], 'target': r6(tgt), 'after_q': r6(mid[a0]), 'share': [r6(x) for x in p],
                                 'penalty': r6(-al * math.log(p[a0])), 'after': [r6(x) for x in Q[s0]], 'penalty_after': r6(-al * math.log(sh(Q[s0])[a0]))})
    return {'visits': n, 'rise': r6(rise), 'fall': r6(fall), 'logged': seen}
out['cql_pass_a3'] = cql_pass(Q01, C('a3'), R)
out['iql_tau05_V_a4'] = IQL[0.5][1][START]
out['constrained_a3_b3'] = {'a3': [r6(q) for q in Qc[C('a3')]], 'b3': [r6(q) for q in Qc[C('b3')]]}
with open(os.path.join(HERE, 'l7_numbers.json'), 'w') as f:
    json.dump(out, f, indent=1, sort_keys=True)
with open(os.path.join(HERE, 'parts', '40_js_l7_0data.js'), 'w') as f:
    f.write('// written by src/l7_numbers.py from the course world engine; do not edit by hand\nwindow.L7=' + json.dumps(out, sort_keys=True, separators=(',', ':')) + ';\n')
print('review', json.dumps(out['cql_review'], indent=0), out['iql_tau05_V_a4'], out['constrained_a3_b3'])
