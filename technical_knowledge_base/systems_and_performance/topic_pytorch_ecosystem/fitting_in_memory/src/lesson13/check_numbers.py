"""Numbers written in the text and in the figures of lesson 13, against card.json and traces.json, and by hand. usage: python -B lesson13/check_numbers.py"""
import html, json, os, re
from statistics import median
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/card.json')); TR = json.load(open(H + '/traces.json')); n = 0
raw = open(H + '/../../index.html').read(); page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)))); sq = page.replace(' ', '')
def ok(c, what):
    global n; n += 1; assert c, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
near = lambda a, b, tol=.051: abs(a - b) <= tol
fl = lambda s: [float(x) for x in re.findall(r'\d+\.\d+', s)]
X, A, M, G = D['extra'], D['adv'], D['more'], D['grid']
# by hand
p = 3186944; layer = 1024 * 256 + 1024; ok(layer == 263168 and layer * 4 == 1052672 and 8 * 64 * 256 == 131072 and 8 * 64 * 1024 == 524288, 'layer'); u = 8 * 64 * 256 * 4 / 1e6
ok(near(p * 4 / 1e6, 12.7) and near(p * 8 / 1e6, 25.5) and near(16 * u, 8.4) and near(4 * 8.405, 33.6) and near(1.05 + .09, 1.2, .07) and near(789760 * 4 / 1e6, 3.2) and near(8 * 16 * u, 67.1) and near(8 * u, 4.2) and near(4 * 8 * 16 * u, 268.4) and near(4 * 8 * u, 16.8) and near(15 * 8 * u, 62.9) and near((4 * 8 + 15 * 8) * u, 79.7) and near((3 + 15) * 8 * u, 75.5) and near(268.4 - 79.7, 188.7), 'blocks')
ok(near(12.7 + 12.7 + 25.5 + 34.8, 85.7) and near(12.7 + 25.5 + 34.8, 73.0) and near(12.75 + 25.50 + 33.62 + 1.05 + 2.75 + 33.55, 109.2) and near(2.10 + .52 + .09 + .04, 2.75, .001) and near(.52 * 2 + .09, 1.14, .012) and near(33.62 + 1.14, 34.76, .001) and 1 + 1 + 3 + 1 + 1 + 1 + 4 + 4 == 16 and near(12.8 + 8 * 33.62 + 8.4 + .7, 290.9) and near(277.43 * 1.048576, 290.9) and near(12.75 + 25.50 + 33.62 + 1.05 + 2.75, 75.7) and near(75.67 + 33.55, 109.2) and near(16.8 + .52, 17.3) and near(8 * 2.71 + .04, 21.72) and near(8 * (34.76 - 33.62) + 0, 9.1, .1) and 3 * 4.2 + 2 * 16.8 + 12.8 == 59.0, 'sums'); ok(near(277.43 * 1.048576, 291, .2) and near(104 * 1.048576, 109, .1) and 286.10 - 277.43 - .59 < 10, 'MiB')
# the puzzle, the moments
ok(all(fl(r['out']) == [12.7, 109.2] for r in D['puzzle']), 'puzzle'); m = D['moments'][0]['out']; ok(all(v in m for v in ('38.3', '73.1', '106.6', '51.1', '109.2', '63.7')), 'moments')
t = TR['batch 8']; R = t['rows']; tot = [t['base'] + sum(q[:5]) for q in R]; i = tot.index(max(tot)); ok(len(R) == 610 and near(max(tot) / 1e6, 109.2) and R[i][5] == 'backward' and i == 151, 'trace'); ok([round(v / 1e6, 1) for v in R[i][:5]] == [1.1, 33.6, 0.0, 33.6, 2.8], 'the peak'); ok(near(tot[288] / 1e6, 63.1) and round(R[288][0] / 1e6, 1) == 6.3 and round(R[288][1] / 1e6, 1) == 17.3, 'two blocks done')
W = [0] + [q[3] for q in R]; st = [j for j in range(len(R)) if W[j + 1] > 3e7 and W[j] < 3e7]; ok([sum(R[j][5] == q for j in st) for q in ('forward', 'backward')] == [1, 34], 'needles')
# what grows, inference, the limit
g = D['grow'][0]['out']; ok(all(v in g for v in ('34.9', '69.7', '145.6', '152.0')) and all(r['out'] == D['grow'][0]['out'] for r in D['grow']), 'grow'); ok(near(X['no_grad, batch 64']['peak'], 59.0) and near(X['no_grad, batch 64']['model'], 12.8) and near(12.8 + 33.6 + 12.6, 59.0), 'no_grad')
e = D['limit'][0]['err']; ok(all(v in e for v in ('277.43 MiB', '586.50 KiB', '286.10 MiB allowed', '32.00 MiB')), 'limit'); ok(near(X['SGD']['between steps'], 12.8), 'SGD')
# checkpointing and pieces
P64, C64 = [fl(l) for l in D['again'][0]['out'].split('\n')[:2]]; ok(P64[:2] == [3.7889, 363.6] and C64[:2] == [3.7889, 174.5] and near(P64[1] - C64[1], 189.1), 'again')
Q = D['round1']
for k, a in (('small', 24), ('width 512', 24), ('width 1024', 23)): q = Q['in turns, ' + k]; ok(round(100 * (q['again'][0] / q['plain'][0] - 1)) == a and 33 <= 100 * (q['again, all of forward'][0] / q['plain'][0] - 1) < 34.5, (k, q))
q = Q['width 1024, pieces in turns']; ok(round(100 * (q['8'][0] / q['1'][0] - 1)) == 42, q); ok(Q['matmuls in backward, checkpoint=True']['aten.addmm.default'] == 12 and Q['matmuls in backward, checkpoint=False'] == {'aten.mm.default': 34}, '12 of 16')
says('about a quarter more: 3.12 to 3.87 ms, 24%'.capitalize(), '24% at width 512 (7.8 to 9.7 ms)', '23% at width 1,024 (26.0 to 32.1 ms)'); ok(Q['no_grad, 64 windows, workspace 0'] == Q['no_grad, 64 windows, workspace 33554432'] and Q['oom.py']['oom events, bytes'] == [33554432], 'no_grad, oom')
s = X['slopes, whole against 8 pieces']; ok(round(s['largest difference'], 8) == 7e-8 or near(s['largest difference'], 7e-8, 1e-8), s); ok(near(s['largest slope'], .52, .005), s); L = [fl(l) for l in D['pieces'][0]['out'].split('\n')]; ok([l[0] for l in L] == [363.6, 231.0, 158.4, 122.0, 103.9] and round(L[3][1], 1) == 13.3, L)
ok((2 + 4 + 6 + 12) / 4 == 6 and 3 / 2 + 9 / 2 == 6, 'mean')
q = D['limits']; ok(all(q[f'{h}, {a} MB'].startswith('fits') and q[f'{h}, {b} MB'].startswith('out of memory') for h, a, b in (('plain', 400, 375), ('checkpoint', 200, 175), ('pieces', 150, 125), ('both', 125, 100))), 'limits'); says('with 390 MB, in step 3', 'with 130 MB, in step 2')
# Advanced
s = D['snippets']; ok(near(s['V 50,257: scores held, let go'][0], 640.2) and near(s['V 50,257: scores held, let go'][1], 537.3) and near(640.2 - 537.3, 103, .2) and s['A1'][0] == s['A1'][1], 'snippets'); ok(near(M['workspace 33554432']['peak'], 109.2) and near(M['width 1024, 1 window, fused']['peak'], 843, .5), 'workspace')
for k, v in (('nothing again', '772.6 7.9'), ('save the matmuls', '655.0 8.3'), ('save attention only', '418.0 9.7'), ('every block again', '405.1 9.8')): r = A['sac: ' + k]; ok(f"{r['peak']:.1f} {r['ms'][0]:.1f}" == v, k); says(v)
v = D['vocab']; ok({r['loss'] for q in v.values() for r in q}.__len__() == 1 and near(v['head'][0]['peak'], 537.3) and near(v['chunks'][0]['peak'], 325.7) and near(v['head'][0]['peak'] - v['chunks'][0]['peak'], 212, .5) and v['chunks'][0]['ms'][0] > 5 * v['head'][0]['ms'][0], 'vocabulary'); says('537.3 3.2', '325.7 17.7')
ok(near(A['save_on_cpu, pin_memory=True']['peak'], 320.0) and round(A['save_on_cpu, pin_memory=True']['ms'][0]) == 61 and round(A['save_on_cpu, pin_memory=False']['ms'][0]) == 235, 'save_on_cpu')
for k, v in (('foreach, the default', 63.8), ('one after the other', 53.1), ('fused', 51.1)): ok(near(X['update, ' + k]['peak'], v), k)
w = M['width 1024, 1 window, foreach, the default']; ok(near(w['peak'], 1010, 1) and near(w['stays'], 606, 1) and near(w['peak'] - w['stays'], 404, 2), w); ok(near(M['batch 1']['peak'], 84.9) and near(M['batch 1']['kept'], 4.4), M['batch 1'])
ok(near(M['checkpoint']['peak'], 174.5) and near(M['plain']['peak'], 363.6) and near(M['8 pieces']['peak'], 122.0), 'more'); ok(near(max(TR['8 pieces, bytes in use']) / 1e6, 122.0), 'trace of the pieces'); ok(near(8 * 64 * 50257 * 4 / 1e6, 102.9) and near(8 * 256 * 50257 * 4 / 1e6, 411.7), 'scores')
# second review
def peak_of(k): t = TR[k]; return max((t['base'] + sum(q[:5]), t['base'], q[:5]) for q in t['rows'])
for k, v in (('batch 64', [38.31, 1.05, 268.96, 0, 33.55, 21.72]), ('batch 64, checkpoint', [38.31, 1.05, 16.78, 63.05, 33.55, 21.72])): _, b, q = peak_of(k); ok([round(z / 1e6, 2) for z in [b] + q] == v, (k, b, q))
bare = [t['base'] + sum(q[:3]) + q[4] for q in R]; ok(near(max(bare) / 1e6, 75.7) and near(bare[st[1]] / 1e6, 73.1) and near(M['workspace 0']['peak'], 75.7), 'the mountain'); says('75.67 + 33.55 = 109.2 MB', 'it was 1,010 MB both times', '843 instead of 1,010 MB')
S, B2 = D['steps'], D['round2']; a = S['kept at width 512']; ok(near(a['allocated'] / 1e6, 71.55) and near((a['allocated'] - a['requested']) / 1e6, 2.1), a); ok(S['places to work, bias=True'] == {'forward': {'1048576': 16, '33554432': 1}, 'backward': {'33554432': 34}} and S['places to work, bias=False']['forward'] == {'33554432': 17}, 'who borrows')
q = [max(r['forward and backward'], r['update']) for r in S['steps, width 1024, 1 window']]; ok(all(near(v, 1010, .5) for v in q), q); q = S['steps, 8 windows']; ok(near(q[0]['forward and backward'], 83.7) and near(q[1]['forward and backward'], 109.2), q)
for k, again in (('all four', 12), ('last left out', 9), ('two as one', 14)): ok(B2['which blocks, small'][k]['multiplied again'] == again, k)
q = B2['which blocks, small']; ok(near(q['last left out']['peak'], 174.5) and near(q['all four']['peak'], 174.5) and near(B2['which blocks, width 1024']['last left out']['peak'], B2['which blocks, width 1024']['all four']['peak']), 'the last block')
q = B2['workspace, width 1024, 64 windows']; ok(near(q['0']['peak'], q['32 MiB']['peak']), 'no gain at width 1024'); q = B2['workspace, small, 8 windows']; ok(q['0']['ms'][0] < 1.03 * q['32 MiB']['ms'][0], 'no slower with 8 windows')
for i, nm in enumerate(('small, 64 windows', 'width 1024, 64 windows', 'width 1024, 256 windows', 'width 2048, 64 windows')): q = D['ways, ' + nm]; ok((q['4 pieces']['ms'][0] < q['again']['ms'][0]) == (i > 0) and 18 < q['again']['more, %'] < 32, (nm, q)); ok(i < 2 or (q['4 pieces']['peak'] < q['again']['peak'] + .5 and q['4 pieces']['more, %'] < q['again']['more, %'] - 5), nm)
import sys; sys.path.insert(0, H); import calc
d = [100 * (calc.peak(*[q[k] for k in ('batch_size', 'block_size', 'd_model', 'n_layer', 'vocab_size', 'again')]) / q['peak'] - 1) for q in G]; ok(len(G) == 22 and max(map(abs, d)) < 1.45, d); print(n, 'checks, all right')
