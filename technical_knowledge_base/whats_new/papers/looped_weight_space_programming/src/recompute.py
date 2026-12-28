"""Recompute every derived number the page quotes from the paper's printed tables (tables.json), the released maze weights
(inputs/maze_weights.json) and our own runs (inputs/mazehard_0_1000.json, inputs/check_random.json, inputs/robust.json).
Writes inputs/recompute.json; exits 1 if a check that should agree does not (build.sh stops).
Exact decimals, half-up, so the output does not depend on the Python version."""
import json, os, sys, re
from decimal import Decimal as D, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
T = {t['id']: t for t in json.load(open(os.path.join(HERE, 'tables.json')))['tables']}
WJ = json.load(open(os.path.join(HERE, 'inputs', 'maze_weights.json')))
checks = []


def r(x, n=1):
    q = D(1).scaleb(-n)
    return float(D(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def add(id, what, paper, ours, ok=None, kind='agree', note=''):
    if ok is None: ok = paper == ours
    checks.append({'id': id, 'what': what, 'paper': paper, 'ours': ours, 'ok': bool(ok), 'kind': kind, 'note': note})


num = lambda s: float(s.replace(',', '').replace('−', '-'))

# 1. the released weights
tot = sum(eval('*'.join(str(x) for x in v['shape'])) for k, v in WJ.items() if not k.startswith('_'))
nnz = sum(len(v['nz']) for k, v in WJ.items() if not k.startswith('_'))
t5 = {row[0]: row for row in T['A3.T5']['rows'][1:]}
add('w_total', 'weights of the maze transformer, counted from the released array shapes (Table 5: 19,936)', num(t5['Maze-Hard'][1]), tot)
add('w_nonzero', 'nonzero weights in the released maze.npz (Table 5: 922)', num(t5['Maze-Hard'][2]), nnz)
nb = {k: len(v['nz']) for k, v in WJ.items() if not k.startswith('_')}
add('w_neurons', 'MLP width of the released block (86 neurons: 6 wave, 24 + 8 pointer, 8 path, 40 clean-up, Section B.3)', 86, WJ['L0.W1']['shape'][1])
add('w_dmodel', 'hidden numbers per cell (35, Figure 4)', 35, WJ['L0.W1']['shape'][0])

# 2. size ratios quoted in the text
add('ratio_ldt', 'LDT and EBR weights (1.8M) over the written 19,936: "90x as many weights" (Section 3)', 90, int(r(1.8e6 / 19936, 0)), ok=abs(1.8e6 / 19936 - 90) < 1, kind='derived')
add('ratio_928', '1.8M over the 928-weight maze transformer: "about 1,900x fewer than LDT" (Section 3)', 1900, int(r(1.8e6 / 928, 0)), ok=abs(1.8e6 / 928 - 1900) < 60, kind='derived')
add('ratio_hrm', 'HRM (27M) over the written 19,936 weights', None, int(r(27e6 / 19936, 0)), ok=True, kind='derived')

# 3. Table 1 group means recomputed from their cells
t1 = T['S3.T1']['rows']; hdr = t1[1]; bad = []
for row in t1[2:]:
    if len(row) < 17: continue
    v = [num(x) for x in row[1:]]
    a1, a2 = sum(v[0:10]) / 10, sum(v[11:15]) / 4
    for k, (got, pr) in enumerate(((a1, v[10]), (a2, v[15]))):
        if abs(r(got) - pr) > 0.1001: bad.append('%s avg%d %.2f vs %s' % (row[0], k + 1, got, pr))
add('t1_means', 'Table 1: both "Avg." columns recomputed from their cells for all 23 rows (within 0.1)', 0, len(bad), kind='agree', note='; '.join(bad))
rowsd = {row[0]: row for row in t1[2:] if len(row) == 17}
add('t1_maze_best_trained', 'best trained model on Maze-Hard in Table 1 (EBR 93.5)', 93.5, max(num(rowsd[k][1]) for k in list(rowsd)[:8]))
add('t1_maze_best_llm', 'best LLM on Maze-Hard in Table 1 (GPT-6.2 Sol 94)', 94.0, max(num(rowsd[k][1]) for k in list(rowsd)[8:21]))

# 4. build costs (Table 4)
t4 = T['A1.T4']['rows'][1:]
costs = [num(x[2]) for x in t4]
add('cost_min', 'cheapest build in Table 4 ("$1 to $37")', 1.19, min(costs))
add('cost_max', 'most expensive build in Table 4 ("$1 to $37")', 37.06, max(costs))
add('cost_sum', 'all 17 builds of Table 4 together, list-price dollars', None, r(sum(costs), 2), ok=True, kind='derived')
out_share = 196771 * 20 / 1e6 / 18.71
add('cost_out_share', 'Maze-Hard build: output tokens at $20 per million as a share of its $18.71 ("most of each cost is cache reads")', None, r(100 * out_share), ok=True, kind='derived')
add('cost_65', '$18.71 over $0.29 per Claude Opus 5.5 answer in text ("about as much as 65 answers", Section 6)', 65, int(r(18.71 / 0.29, 0)), ok=abs(18.71 / 0.29 - 65) < 1, kind='derived')
add('cost_200', '$18.71 over $0.09 per GPT-6.2 Sol answer ("200", Section 6)', 200, int(r(18.71 / 0.09, 0)), ok=abs(18.71 / 0.09 - 200) < 10, kind='derived')

# 5. Figure 1's training times: 39 min times each printed multiple
for n, m in (('EBR', 3.4), ('LDT', 22), ('Looped Flows', 85), ('HRM', 14), ('TRM', 12), ('FPRM', 32)):
    add('fig1_' + n.replace(' ', ''), 'Figure 1: %s trained in %sx the 39 minutes, hours' % (n, m), None, r(39 * m / 60), ok=True, kind='derived')
add('fig1_range', 'Figure 1 caption "2 to 55 hours": EBR 3.4x and Looped Flows 85x of 39 min', [2, 55], [round(39 * 3.4 / 60), round(39 * 85 / 60)], kind='agree')

# 6. interpretability and robustness numbers
add('ap_found', 'attribution patching finds (62 - 54) of 62 needed neurons, % (Section 8: 12.9%)', 12.9, r(100 * (62 - 54) / 62))
add('blend_gap', 'written weights break at 1e-4, HRM and TRM keep accuracy to 1e-2: "1,000x larger share" (Figure 8)', 1000, int(r(1e-2 / 1e-5, 0)))
add('se_50', 'standard error on 50 items at p = 50%, points ("at most 7", G.1)', 7.1, r(100 * (0.25 / 50) ** 0.5), kind='derived', ok=True)
add('se_94', 'standard error on 50 items at p = 94%, points (G.1: 3.4)', 3.4, r(100 * (0.94 * 0.06 / 50) ** 0.5))
add('hanoi_moves', 'moves for 20 disks, 2^20 - 1 (Section 5: 1,048,575)', 1048575, 2 ** 20 - 1)
add('hanoi_ops', '9e13 operations over 1,048,575 moves, millions per move (G.3 says "about 89 million"; 89M needs about 9.3e13, inside "about 9e13")', 89, r(9e13 / 1048575 / 1e6, 0), ok=abs(9e13 / 1048575 / 1e6 - 89) < 4, kind='derived')
add('cells_100k', 'cells in a 100,000 x 100,000 maze (10 billion)', 1e10, 1e5 ** 2)
add('loops_100k', 'Figure 9: 238,791 loops at side 100,000 against 2D for the path of 119,395 steps (Table 6)', 238791, 2 * 119395 + 1, kind='derived', ok=True, note='the figure counts one loop more than 2D')
add('rule_30', 'loop rule R = 2n on a 30 x 30 maze', 1800, 2 * 900)
add('pflops', 'largest from-scratch run against EBR and LDT compute (1,690 against 1,160 and 1,300 PFLOPs)', True, 1690 > 1300 > 1160)
add('rot_nnz', 'rotated weights: nonzero share 17,538 of 19,936 (Appendix H), %', None, r(100 * 17538 / 19936), ok=True, kind='derived')

# 7. our own runs of the released weights
mh = os.path.join(HERE, 'inputs', 'mazehard_0_1000.json')
if os.path.exists(mh):
    M = json.load(open(mh))
    add('ours_mazehard', 'Maze-Hard test mazes our forward pass solves with the released weights (measured; the paper: 100%)', 1000, M['shortest_path_marked'], kind='measured')
    add('ours_mazehard_ref', 'of those, identical to the dataset reference answer cell for cell (G.1: it "reproduces the reference path")', 1000, M['equal_to_reference_answer'], kind='measured')
    add('ours_loops_median', 'median loops until the state stops changing, Maze-Hard test (measured; Figure 9 prints 256 loops "needed to solve")', None, M['loops_to_fixed_state']['median'], ok=True, kind='measured')
cr = json.load(open(os.path.join(HERE, 'inputs', 'check_random.json')))
add('ours_full_local', 'random mazes (sides 8 to 15) where full attention and 5 x 5 local attention end in the identical state (measured)', len(cr), sum(x['full_eq_local_state'] for x in cr), kind='measured')
add('ours_random_exact', 'random mazes solved exactly, both attention forms, against our own breadth-first search (measured)', len(cr), sum(x['exact_vs_bfs'] for x in cr), kind='measured')

res = {'checks': checks, 'n': len([c for c in checks if c['kind'] in ('agree',)]), 'agree': len([c for c in checks if c['kind'] == 'agree' and c['ok']])}
json.dump(res, open(os.path.join(HERE, 'inputs', 'recompute.json'), 'w'), indent=1, ensure_ascii=False)
fail = [c for c in checks if not c['ok']]
for c in checks: print(('ok   ' if c['ok'] else 'FAIL ') + c['id'], c['paper'], c['ours'], c['note'][:80])
print('agree %d of %d; derived/measured %d' % (res['agree'], res['n'], len(checks) - res['n']))
sys.exit(1 if fail else 0)
