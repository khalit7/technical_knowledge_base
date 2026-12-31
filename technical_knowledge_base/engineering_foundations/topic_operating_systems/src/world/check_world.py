"""Works out the by-hand facts a second way, then compares counts with the kept runs (runs/*.txt).  python3 check_world.py"""
import itertools, math, random, sys
from fractions import Fraction as Fr
import small_machine as M
import build_numbers as N

bad, n = [], 0
F = M.facts()


def same(what, a, b, tol=0):
    global n; n += 1; ok = abs(a - b) <= tol if tol else a == b; print('ok  ' if ok else 'BAD ', what, a, '' if ok else f'!= {b}')
    if not ok: bad.append(what)


# ---- lesson 5: millisecond strings, written down by hand (T, E, N; . = idle)
hand = {'first come first served': 'T' * 13 + 'E' * 7 + 'N' + '.' * 5 + 'N' + '.' * 5 + 'N', 'slices of 3 ms': 'TTTEEENTTTEEETTTNETTTTN'}
for k, line in hand.items():
    f = F['lesson 5'][k]; full = {'T': 'trainer', 'E': 'evaluator', 'N': 'notebook'}
    mine = ['.'] * f['all_done']
    for r in f['runs']: mine[r['start']:r['end']] = r['who'][0].upper() * (r['end'] - r['start'])
    same(k + ': who runs in each ms', ''.join(mine), line)
    for c, who in full.items():
        end = line.rindex(c) + 1; same(f'  {who} ends', f['end'][who], end); same(f'  {who} waits', f['waited'][who], end - line.count(c) - (10 if c == 'N' else 0))
    same('  switches', f['switches'], sum(a != b for a, b in itertools.pairwise(line.replace('.', ''))))
two = F['lesson 5']['two CPUs, slices of 3 ms']; same('two CPUs: idle', two['idle'], 2 * two['all_done'] - 23)
# ---- lesson 6 in whole numbers: count slices k; v = k * 14 / w; owed >= 0 means k * 10 <= w * (all slices so far)
w = {'trainer': 7, 'evaluator': 2, 'notebook': 1}; k = dict.fromkeys(w, 0); order = []
for i in range(10): may = [x for x in w if k[x] * 10 <= w[x] * i]; x = min(may, key=lambda x: Fr(k[x] + 1, w[x])); order.append(x); k[x] += 1
same('EEVDF order', F['lesson 6']['eevdf']['order'], order); same('EEVDF shares', k, w)
k = dict.fromkeys(w, 0); order = []
for i in range(10): x = min(w, key=lambda x: Fr(k[x], w[x])); order.append(x); k[x] += 1
same('smallest first order', F['lesson 6']['smallest first']['order'], order)
for r in F['lesson 6']['eevdf']['rows']: assert abs(sum(r['owed'].values())) < 1e-9
same('owed time adds up to 0 in every row', True, True)
# ---- lesson 7
lim = lambda th, ms: ms if th * ms <= 200 else (th * ms - 1) // 200 * 100 + (th * ms - (th * ms - 1) // 200 * 200) / th
for key, v in F['lesson 7'].items():
    if isinstance(v, dict): a = key.split(); th, ms = int(a[0]), int(a[2]); same('limit: ' + key, v['took'], ms if th <= 2 else lim(th, ms))
# ---- lessons 8 to 10
for who, t in M.TABLES.items(): same(f'134 in the {who}', F['lesson 8']['134 leads to'][who], int(str(t[1]) + '34'))
same('frames used at first', len({f for t in M.TABLES.values() for f in t.values()}), 7); same('pages wanted in the end', 7 + 1 + 1, 9)
fk = M.fork_story(); same('fork: frames in use', [r['frames'] for r in fk['rows']], [4, 5, 5, 6, 6]); same('fork: copies, faults, shared', [fk['copies'], fk['faults'], fk['still_shared']], [2, 4, [0, 2]])
same('table reads inside a guest', F['lesson 19']['inside a guest, 4 levels each'], 5 * 4 + 4)
# ---- lesson 11
h = F['lesson 11']; same('holes add up', h['free'], 28 - 8 - 6 - 2); same('largest hole', h['largest'], 5); same('after freeing metrics too', h['after_metrics_too'][0][1], 5 + 6 + 4)
# ---- lessons 12 and 13, by running random orders
def walk():
    x, reg, pos = 20, [0, 0], [0, 0]; seq = [0, 0, 0, 1, 1, 1]; random.shuffle(seq)
    for t in seq: p = pos[t]; pos[t] += 1; reg[t] = x if p == 0 else reg[t] + (8, 5)[t] if p == 1 else reg[t]; x = reg[t] if p == 2 else x
    return tuple(seq), x
random.seed(1); found = dict(walk() for _ in range(5000)); same('orders of two threads', len(found), math.comb(6, 3)); same('results', {str(v): sum(x == v for x in found.values()) for v in (25, 28, 33)}, {str(a): b for a, b in F['lesson 12']['results'].items()})
def locks(o1, o2):
    P = [[(1, o1[0]), (1, o1[1]), (0, o1[1]), (0, o1[0])], [(1, o2[0]), (1, o2[1]), (0, o2[1]), (0, o2[0])]]; pos, held, seq = [0, 0], set(), ''
    while True:
        can = [t for t in (0, 1) if pos[t] < 4 and not (P[t][pos[t]][0] and P[t][pos[t]][1] in held)]
        if not can: return seq, pos == [4, 4]
        t = random.choice(can); take, l = P[t][pos[t]]; held.symmetric_difference_update({l}); pos[t] += 1; seq += str(t)
for key, o in (('opposite order', 'LM'), ('same order', 'ML')): s = dict(locks('ML', o) for _ in range(3000)); same('two locks, ' + key, [F['lesson 13'][key]['end_well'], F['lesson 13'][key]['stuck']], [sum(s.values()), sum(not v for v in s.values())])
q = F['lesson 13']['queue']; same('queue: all done', q['all_done'], 3 + 7 * 7); same('queue: never more than two inside', max(sum(p <= t for p in q['put']) - sum(g <= t for g in q['taken']) for t in range(53)), 2)
# ---- lesson 16: what must be true
same('beside with fsync: never broken', any('broken' in r['possible'] for r in F['lesson 16']['beside, with fsync']), False); same('in place: broken after every step', [('broken' in r['possible']) for r in F['lesson 16']['in place']], [False, True, True, True, True])
same('beside without fsync: broken after the rename', F['lesson 16']['beside, without fsync'][5]['possible']['broken'], 2 * (2 ** 3 - 1))

# ---- the runs
R = N.runs(); g = lambda l, key: next(v for k, v in R[f'lesson {l}'].items() if k.startswith(key))
same('three programs share 3 s', sum(g(0, 'CPU')), 3, .1); same('unbuffered reads: one per byte and one for the end', g(1, 'read')[0], 100_001); same('buffered: 100,000 / 4,096 and one for the end', g(1, 'read')[1], math.ceil(100_000 / 4096) + 1)
same('forks in the loop', g(2, 'proc'), [F['lesson 2']['loop of two forks, child leaves the loop'], F['lesson 2']['loop of two forks, child goes on in the loop']]); same('exit codes', g(4, 'exit codes (TERM'), [0, 128 + 2, 128 + 9])
b = g(5, 'vol'); same('two busy programs: a switch about every 3 ms (base slice of 6.8 here)', 2000 / (b[1][2] + b[2][2]), 3, .5); same('200 sleeps, 200 voluntary switches', b[4][1], 200, 5)
for (e, got), w_ in zip(g(6, 'share'), (1024, 335, 110)): same(f'share of weight {w_}', got, 100 * w_ / 1469, 1)
same('16 threads are stopped in nearly every period', g(7, 'threads')[2][2] / g(7, 'threads')[2][1], 1, .1); f = g(9, 'faults at'); same('first touch: a fault per page', f[2:5], [2500, 0, 7500]); same('huge pages: 42 MiB / 2 MiB', f[6], 21, 2); same('mapped file: 2,500 / 16', g(9, 'faults for'), 157, 5); same('copy-on-write: a fault per page written', g(9, 'worker')[1][0], 2500, 20)
r = g(10, 'resident'); same("the shares add up to the container's memory", r[1], g(10, 'whole'), 10); same('resident counts shared pages three times', r[0] - r[1], 2 * 200 * .9, 40)
same('lost additions in C', all(10_000_000 <= x < 20_000_000 for x in g(12, 'C')), True); p = g(12, 'Python'); same('locked is exact', p[2][1:] + p[5][1:], [2_000_000] * 6)
same('cold, warm, warm, cold', g(15, 'bytes'), [10_240_000, 0, 0, 10_240_000]); same('each wall stops one thing', g(18, 'worked'), [7, 6, 5, 4, 3, 2, 1, 0]); same('exits: three letters and the halt', g(19, 'exits'), 4)
for way, after, res in g(16, 'way'): same(f'power cut, {way}, after {after}', 'BROKEN' in res and way == 'beside', False)
print('OK' if not bad else 'BAD', f'{n} checks, {len(bad)} wrong', bad); sys.exit(bool(bad))
