"""Numbers and claims written in the text and in the figures of lesson 11, against card.json and cpu.json, and by hand. usage: python -B lesson11/check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/card.json')); C = json.load(open(H + '/cpu.json')); n = 0
raw = open(H + '/../../index.html').read(); page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)))); sq = page.replace(' ', '')
def ok(c, what):
    global n; n += 1; assert c, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
fl = lambda s: [float(x) for x in re.findall(r'\d+\.\d+', s)]
# the puzzle and the queue
R = [fl(r['out'] if isinstance(r, dict) else r) for r in D['programs']['puzzle']]; a, b = [r[0] for r in R], [r[1] for r in R]; ok(len(R) == 5 and round(R[-1][0], 1) == .2 and round(R[-1][1], 1) == 16.6, 'puzzle'); says(f'timer 1 gave {min(a):.2f} to {max(a):.2f} ms, timer 2 gave {min(b):.1f} to {max(b):.1f} ms')
r = fl(D['programs']['ahead'][-1] if isinstance(D['programs']['ahead'][-1], str) else D['programs']['ahead'][-1]['out']); ok(f'{r[2]:.2f}' == '0.12' and r[3] == 47.5, 'ahead'); says('After 0.12 ms', 'takes 47.5 ms')
# waiting
W, E = D['waits']['ms for the line, one matmul in the queue'], D['waits']['ms for the line, nothing in the queue']
for k, t in (('.item()', 'one.item()'), ('print', 'print(one)'), ('.cpu()', 'small.cpu()'), ('if one > 0', 'if one > 0:'), ('small[small > 0]', 'small[small > 0]'), ('synchronize', 'torch.cuda.synchronize()')): says(f'{t} {W[k][0]:.1f} {E[k][0]:.3f}'); ok(16.0 <= W[k][1] and W[k][2] <= 17.1, k)
for k, t in (('small + 1', 'small + 1'), ('.shape', 'small.shape'), ('print shape', 'print(small.shape)')): says(f'{t} {W[k][0]:.3f} {E[k][0]:.3f}')
ok(f"{W['.detach()'][0]:.3f}" == '0.002' and f"{W['isnan().any() in if'][0]:.1f}" == '16.6', 'detach, isnan')
for i in range(3): q = D['queue'][f'run {i}']; ok(q['first calls over 0.5 ms'][0] == 512 and q['median before'][0] <= .005 and round(q['median after'][0], 1) == 2.2, 'queue')
S = D['steps']; k0 = 'batch 64, width 512'; k6 = k0 + ', 6 ms of other Python work in each step'
x = [S[k0]['per step, never'], S[k0]['per step, every 10th'], S[k0]['per step, .item() in every step']]; y = [S[k6][k] for k in ('never', 'every 10th', 'every step')]
says('only calls the step ' + ' '.join(f'{v[0]:.2f}' for v in x), 'of other work ' + ' '.join(f'{v[0]:.2f}' for v in y)); ok(max(v[2] - v[1] for v in x + y) < .5 and round(y[2][0] - y[0][0]) == 5, 'steps')
# timing
F = D['first']; p = F['fresh process, 5 times']; rng = lambda v, d: f'{min(v):.{d}f} to {max(v):.{d}f}'; M = lambda i: [q['matmuls 1 to 6'][i] for q in p]; ok(len(p) == 5, 'five')
says('uses the card ' + rng([q['the first line on the card'] for q in p], 0), 'first matmul ' + rng(M(0), 0), 'second matmul ' + rng(M(1), 2), 'third matmul ' + rng(M(2), 2), rng([q['after empty_cache'] for q in p], 2), rng([q['and the next'] for q in p], 2)); ok(min(M(0)) / max(M(2)) > 20, '20 times')
ok(f"{F['synchronize with nothing to wait for'][0]:.3f}" == '0.002' and f"{F['a small sum: wait each time'][0]:.3f}" == '0.007' and round(F['1,000 small sums, wait once'][0], 1) == 3.6, 'small'); t = F['benchmark.Timer, ms']; says(f"median of {t['median']:.2f} ms, and {t['iqr']:.2f} ms")
u = D['programs']['use_timing'][-1]; u = fl(u if isinstance(u, str) else u['out']); ok(7 < u[3] / u[0] < 9 and u[4:] == [1.94, 2.13], 'use_timing')
# the late error
N = D['late']['line named, 6 runs']; ok(len(N['late']) == 6 and all(v[0][0] == '14' for v in N['late']) and all(v[0][0] == '10' for v in N['late, blocking']) and D['late']['as usual']['out'].count('three lines later') == 2, 'late'); L = open(H + '/code/late.py').read().split('\n'); ok('table[x]' in L[9] and 'twice.item()' in L[13], 'lines')
z = D['late']['afterwards']; ok(all(f'{w} AcceleratorError' in z for w in ('torch.zeros(2, device=device)', 'table.cpu()', 'torch.cuda.synchronize()')) and '+ 1 works' in z, 'afterwards'); ok('IndexError' in C['late']['err'], 'CPU')
# claims beside the programs
X = D['claims']; v = X['one step only, line named']; ok(all(v[k] == ['total = rows.sum()'] * 6 for k in ('with the matmul', 'without it')) and all(q[0][0] == '14' for q in N['no work before']), 'one step'); er = X['errors behind one matmul: ms until Python has them'].values(); lo = [q[0][0] for q in er]; ok(len(lo) == 4 and .01 <= min(lo) and max(lo) < .02 and round(max(q[0][2] for q in er), 1) == 18.7 and X['works after them'] == 64, 'errors at once'); says(f'after {min(lo):.3f} to {max(lo):.3f} ms')
sz = X['timer 1 and timer 2 by size']; says(f"({sz['4096'][1][0]:.2f} in our test)", f"{sz['4096'][0][0]:.3f} ms against {sz['8192'][0][0]:.3f}"); ok(944 + 527 == round(1.37 * 1024 * MiB) if (MiB := 1048576 / 1e6) else 0, 'CUDA'); says('47.3 to 48.0', '1.6 to 2.4', '9.9 to 52.5', '8.7 to 17.7')
# copies
K = D['copies']; Q = K['behind one matmul, python is back']; big, sml = Q['256 pictures, 154 MB'], Q['x of the small GPT, 4 kB']; w = ['ordinary, non_blocking=False', 'ordinary, non_blocking=True', 'pinned, non_blocking=False', 'pinned, non_blocking=True']
g = lambda v: f'{v:.1f}' if v > 1 else f'{v:.2f}'; says(*[f'{g(big[k][0])} ms {g(sml[k][0])} ms' for k in w]); ok([round(v) for v in big[w[0]][1:] + big[w[1]][1:]] == [23, 35, 23, 27], 'spread')
c = K['256 pictures']; says(f"the copy took {c[w[3]]['copy is done'][0]:.1f} ms from pinned memory (5.4 to 6.3) and {c[w[0]]['copy is done'][0]:.1f} ms from ordinary", f"{c['pin_memory() itself'][0]:.1f} ms for the 154 MB ({c['pin_memory() itself'][1]:.1f} to {c['pin_memory() itself'][2]:.1f})"); ok(round(256 * 3 * 224 * 224 * 4 / 1e6) == 154, 'MB')
A, B = D['loop']['0 ms of other Python work'], D['loop']['20 ms of other Python work']; says(f'.to("cuda") {B[w[0]][0]:.1f} 11 waiting', f'.to("cuda") {B[w[2]][0]:.1f} 5.4 waiting', f'non_blocking=True {B[w[3]][0]:.1f} 0 waiting', f'{B[w[1]][0]:.1f} ms: no gain', f'{A[w[2]][0]:.1f} ms a round from pinned', f'({A[w[0]][0]:.1f} without, {A[w[1]][0]:.1f} with)'); ok(A[w[2]][0] == A[w[3]][0] or round(A[w[2]][0], 1) == round(A[w[3]][0], 1), 'pinned, no work'); ok(max(v[2] - v[1] for v in [*A.values(), *B.values()]) < .7, 'loop spread'); G = list(D['loop']['small GPT, ms for each step'].values()); ok(max(v[1] for v in G) < min(v[2] for v in G) and min(v[0] for v in G) > 2.15 and max(v[0] for v in G) < 2.45, 'small GPT')
# memory
m = D['memory']; o = m['more']; says(f"{o['card, MB']:,.0f} MB", f"other {o['used on the card, not by tensors, MB']:.0f}"); d, kpt = o['ms for 1,000 MB: from the driver, from what is kept']; ok(f'{d[0]:.2f}' == '1.70' and f'{kpt[0]:.3f}' == '0.002' and o['one number'] == [512, 2 ** 21], 'driver')
MiB = 1048576 / 1e6; ok(round(96 * MiB) == 101 and round(953.67 * MiB) == 1000 and round(470.83 * MiB) == 494 and round(429.17 * MiB) == 450 and round(45 * 20 * MiB) == 944 and round(294.61 * MiB) == 309, 'MiB')
er = m['pieces']['err']; ok(all(v in er for v in ('96.00 MiB', '29.97 GiB', '953.67 MiB allowed', '470.83 MiB', '429.17 MiB')) and '573' in m['pieces_first45']['out'] and 'err' in m['pieces, expandable'], 'pieces')
f = m['growing, as usual, limit 2300 MB']; ok('288.00 MiB' in f['err'] and '294.61 MiB' in f['err'] and 'batch 9' in f['out'] and 'batch 10' not in f['out'], '2,300'); ok('batch 8' not in m['growing, as usual, limit 2200 MB']['out'] and all('batch 10' in m[f'growing, {v} MB']['out'] for v in ('expandable, limit 2200', 'expandable, limit 2300', 'as usual, limit 2400', 'expandable, limit 2400')), 'growing')
# review round 1
Q1, Q2 = D['round 1, blocks'], D['round 1, causes']; ok(Q2['one wrong step: where Python hears of it'] == {'sum never used before': ['sum'] * 3, 'sum used once before': ['times 2'] * 3} and Q2['who pins'] == "{0: [True, 'the main thread'], 1: [True, 'a thread of its own']}" and Q2['row -1 of 43'] == [42, True], 'causes')
rs = {float(k): v for k, v in json.loads(Q1['reserved for one tensor of so many MB']).items()}; ok([round(rs[k]) for k in (1, 2, 10, 100, 1000)] == [2, 21, 21, 101, 1000], 'block sizes')
st = {k: json.loads(v) for k, v in Q1['240, dropped, 96 kept, 240 again'].items()}; ok(st['as usual'][2] == [336, 482] and st['expandable'][2] == [336, 357] and Q1['drop every second one, then 100 MB']['90 of 10 MB, expandable'].count('fails') == 1, 'growing block')
nb = Q2['ordinary memory, non_blocking=True, python is back: behind a matmul, queue empty']; ok(all(nb[k][0][0] < .15 for k in nb if int(k) <= 1000000) and nb['4000000'][0][0] > 16 and nb['64000000'][0][0] > 16, 'where it begins to wait')
z = Q2['1,000 sums of four numbers: handed over, done']; says(f'four numbers: {z[1][0]:.2f} ms, 0.004 for each', f'calls over took {z[0][0]:.2f}'); rl = Q2['a round of the loop, ms']; says(f"the matmul alone {rl['only the matmul'][0]:.1f}, which would make 22"); ok(9 <= c[w[0]]['copy is done'][0] and round(rl['only the copy, ordinary'][0]) == 14, 'copy alone')
says(f"after {Q2['cholesky of a bad table, behind a matmul'][0][0]:.1f} ms", f"after {Q2['out of memory, behind a matmul'][0][0]:.1f} ms", '3,186,944 × 3 × 4 = 38 MB'); ok(round(3186944 * 12 / 1e6) == 38 and 944 - 472 == 472 and 'allocated  472' in m['pieces_first45']['out'], 'sums')
# review round 2
Z = D['round 2, pause']; e = Z['one wrong step, line named']; ok(e == {'as usual': ['sum'] * 3, 'CUDA_MODULE_LOADING=EAGER': ['.item()'] * 3} and Z['a wrong look-up, then only a copy to the card'] == {'plain': ['the copy'] * 3, 'non_blocking=True': ['no error'] * 3}, 'late, round 2')
q = Z['a round, measured on the card']['both']; ok(all(round(v['copy, on the card'][0], 1) == 5.3 and round(v['matmul, on the card'][0], 1) == 14.7 for v in q), 'copy and matmul on the card'); i = Z['matmul on the card after so many ms without work']; ok(all(round(v[0], 1) == 14.8 for v in i['5.4']) and round(i['0'][0][0], 1) == 16.6, 'pause')
q = Z['ordinary memory, non_blocking=True, behind a matmul: python is back, by bytes']; ok(round(q['2097152'][0], 2) == .09 and round(q['2097156'][0], 1) == 16.7 and q['2200000'][0] > 16, '2 MiB'); says('2,097,152 bytes, about 2 MB', 'still after 0.09 ms', '16.7 ms, and so for')
p = 20 * MiB; ok(round(12 * p) == 252 and round(12 * p - 96) == 156 and 16 * p < 336 < 17 * p and round(17 * p) == 357 and round(st['as usual'][0][1]) == 241 and st['expandable'][0][1] == 252, 'portions'); says('241 − 96 = 145', '17 × 20.97 = 357'); ok(round(S[k0]['python alone'][0], 2) == 2.95 and round(D['waits']['ms for the line, one matmul in the queue']['.to(card) ordinary, 4 kB'][0], 1) == 16.7, 'python alone'); says('It took 16.7 ms in the same test')
# figures
J = open(H + '/../parts/51_js_rg_figs.js').read(); ok(all(v in J for v in ('[0,494,B', '[494,944,O', '[944,1000', '30.9', '25.7', '20.3', "'145'", '33125', '32125', "'546'")), 'figures'); ok(D['steps']['torch'] == '2.16.0+cu132', 'version'); print(n, 'checks, all right')
