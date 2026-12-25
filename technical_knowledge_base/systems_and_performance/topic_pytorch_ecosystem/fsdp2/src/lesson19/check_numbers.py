"""Hand calculations and quoted numbers of lesson 19 against l19.json and speed.json. python3 lesson19/check_numbers.py (after build.sh)"""
import html, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l19.json')); F, P, A = D['facts'], D['programs'], D['advanced']; page = open(H + '/../../index.html').read(); figs = open(H + '/../parts/51_js_fs_figs.js').read()
text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page, flags=re.S)))).replace(' ,', ',').replace(' .', '.'); bad = []; n = 0
def ok(what, cond):
    global n; n += 1
    if not cond: bad.append(what)
def says(*t):
    for x in t: ok('not on the page: ' + x, x in text)
mb = lambda b, d=1: f'{b / 1e6:.{d}f}'; N = 3186944; M = 4 * N
# 1 and 2: copies, rows, slopes by hand
ok('model', M == 12747776 and mb(M) == '12.7' and mb(2 * M) == '25.5' and mb(4 * M) == '51.0' and mb(M / 4) == '3.2'); says('3,186,944', '12,747,776', '51.0 MB')
held = [int(x.split()[-2].replace(',', '')) for x in P['puzzle fsdp']['out'].splitlines()[:4]]; ok('parts', sum(held) == M and held[0] - held[3] == 1024 == 256 * 4)
ok('puzzle: equal losses', P['puzzle ddp']['out'].splitlines()[4:] == P['puzzle fsdp']['out'].splitlines()[4:])
W = [[1, 6, 3], [2, 1, 2], [3, 4, 1]]; X, Y = [[2, 0, 0, 1], [0, 2, 0, 0]], [[0, 0, 1, 0], [2, 0, 0, 2]]
def slopes(x, y):
    g = [[0.] * 3 for _ in 'ehs']
    for a, b in zip(x, y):
        for j in range(3): g[a][j] += (W[a][j] / sum(W[a]) - (j == b)) / 4
    return g
S = [slopes(x, y) for x, y in zip(X, Y)]; mean = [[(a + b) / 2 for a, b in zip(*r)] for r in zip(*S)]; near = lambda u, v: all(abs(a - b) < 6e-5 for p, q in zip(u, v) for a, b in zip(p, q))
js = lambda k, end=r'\]\]': json.loads(re.sub(r'(?<![\d])\.(\d)', r'0.\1', re.search(r'[,\s]' + k + r'=(\[\[.*?' + end + r')(?=[,;])', figs).group(1)))
ok('slopes by hand, rank 0', near(S[0], js('SL', r'\]\]\]')[0])); ok('slopes by hand, rank 1', near(S[1], js('SL', r'\]\]\]')[1])); ok('mean', near(mean, js('ME')))
out = [json.loads(x.split(': ')[1]) for x in P['table']['out'].splitlines()[-2:]]; ok('table.py', near(mean, out[0] + out[1]))
# 3: calls and bytes
E = D['trace']['events']; g = [e for e in E if e['event'] == 'gather']; r = [e for e in E if e['event'] == 'reduce']; ok('9 and 5', (len(g), len(r)) == (9, 5)); ok('sizes', {e['bytes_out'] for e in g} == {112640, 3159040} and {e['bytes_in'] for e in r} == {112640, 3159040})
top = {}
for e in E: top.setdefault(re.sub(', end', '', e['event']), []).append(e['sum'])
ok('forward 6.4', mb(top['forward, block 0'][0]) == mb(top['forward, block 3'][0]) == '6.4' == mb(112640 + 2 * 3159040)); ok('backward block 3', abs(top['backward, block 3'][0] - (112640 + 3 * 3159040)) < 4096); ok('fullest', max(e['sum'] for e in E) == top['backward, block 2'][0] == 112640 + 4 * 3159040); ok('backward block 0', abs(top['backward, block 0'][0] - (112640 + 3 * 3159040)) < 4096); ok('between', top['between'][0] == 112640)
# 4: memory by units, early, alone
mem = lambda how, k, w, l: next(m for m in D['memory'] if (m['how'], m['ranks'], m['width'], m['layers']) == (how, k, w, l)); ok('69.9, 53.4', (mb(mem('root', 4, 256, 4)['highest']), mb(mem('blocks', 4, 256, 4)['highest'])) == ('69.9', '53.4'))
ok('train', P['one']['out'] == P['train_fsdp']['out'] == P['train_fsdp, 4 ranks']['out']); ok('early', len({x.split('loss ')[1] for x in P['early early']['out'].splitlines()}) == 1); ok('alone', P['alone']['out'] == 'rank 0: validation loss 3.8033' and f"{F['loss of batch 99, one process, new model']:.4f}" == '3.8033'); ok('new parameters', F['too early'] == {'old tensors with a slope': 0, 'of': 52, 'new ones with a slope': 52, 'old and new the same object': 0})
# 5: bytes received on two ranks, by hand from the recorded calls
c = F['fsdp, one pass']; rec = sum(b for k, b, _ in c if k == 'gather') + sum(b / 2 for k, b, _ in c if k == 'reduce'); ok('19.1', mb(rec) == '19.1' and abs(rec / M - 1.5) < .01); ok('14 and 2', len(c) == 14 and sum(k.startswith('all-reduce') for k in F['ddp, second pass']) == 2)
half = sum(b / 2 for k, b, _ in c if k == 'gather') + sum(b / 2 for k, b, _ in c if k == 'reduce'); ok('16 bits: 12.7', mb(half) == '12.7'); pc = F['policy']['param_dtype']['calls']; ok('16 bits, recorded', sum(int(k.split()[1]) * v for k, v in pc.items() if k.startswith('gather')) * 2 == sum(b for k, b, _ in c if k == 'gather'))
R = [mem('ddp', 4, 512, 8), mem('blocks', 2, 512, 8), mem('blocks', 4, 512, 8)]
for m in R: says(mb(m['between steps']) + ' MB', mb(m['highest']) + ' MB')
says('151.7 to 75.8', '248.9 to 159.4', '518.1 to 443.6'); ok('view', mb(mem('view', 4, 512, 8)['highest']) == '443.6' and mb(mem('view', 4, 512, 8)['between steps']) == '404.4')
ok('pieces', F['four pieces']['exchange every time'] == {'gather': 36, 'reduce': 20} and F['four pieces']['only the last'] == {'gather': 36, 'reduce': 5}); ok('keep whole', sum(v for k, v in F['reshard_after_forward=False'].items() if k.startswith('gather')) == 5)
# 6
L = lambda k: [x.split('loss ')[1] for x in P[k]['out'].splitlines()]; ok('checkpoint', L('save') == L('load') == L('load, 1 rank') == ['3.167831', '2.940584'] and L('one_file') == ['3.167831']); says('3.167831', '2.940584'); ok('38.3', mb(D['files']['whole.pt']) == '38.3'); ok('9.6', mb(3 * M / 4) == '9.6')
# 7
ok('norm', abs(math.hypot(7.6101, 8.0850) - 11.1032) < 2e-4 and f'{7.6101 ** 2:.2f} {8.085 ** 2:.2f}' == '57.91 65.37' and abs(57.91 + 65.37 - 123.28) < 1e-9 and f'{math.sqrt(123.28):.3f}' == '11.103'); ok('loss in 16', '3.781250' in P['sixteen']['out'] and '3.789775' in P['sixteen']['out'])
# 8: the rule
Q = {'blocks': [], 'ddp': []}
for m in D['memory']:
    if m['how'] not in Q: continue
    kept = mem('ddp', 4, m['width'], m['layers'])['kept after forward']; e = 20 * m['numbers'] + kept if m['how'] == 'ddp' else 16 * m['numbers'] / m['ranks'] + 16 * m['numbers in a block'] + kept; Q[m['how']].append(round(100 * (e / m['highest'] - 1)))
ok(f'rule {Q}', (min(Q['blocks']), max(Q['blocks']), min(Q['ddp']), max(Q['ddp'])) == (13, 21, 4, 16)); m = R[2]; ok('rule inputs', (mb(4 * m['numbers']), mb(4 * m['numbers in a block']), mb(R[0]['kept after forward'], 0)) == ('101.1', '12.6', '34')); ok('185.5', f'{101.1 + 50.4 + 34:.1f}' == '185.5')
ok('3 billion', 5 * 12 == 60 and 4 * 12 / 2 + 1.5 == 25.5 and 4 * 12 / 4 + 1.5 == 13.5 and 32 - 25.5 == 6.5 and 32 - 13.5 == 18.5); ok('7 billion', 28 / 32 == .875 and 28 + 3.5 == 31.5 and 14 + 3.5 == 17.5)
# round 1: the way back, two moments, measuring one's own model, the bill again, loading, 16 bits
B0, R0 = D['moments']['blocks'], D['moments']['root']; ok('two moments', [mb(B0['way back, most borrowed'][f'block {i}']['all']) for i in (3, 2, 1, 0)] == ['45.0', '40.5', '32.9', '22.1'] and mb(B0['highest']['backward']['borrowed']) == '6.4' and abs(B0['highest']['backward']['all'] - 53.4e6) < 1e5)
says('4 × 3.16 + 0.1 = 12.7 MB', '2 × 12.748 = 25.5 MB', '5 × 12.748 = 63.7 MB'); ok('one piece', f'{2 * 12.748:.1f} {5 * 12.748:.1f}' == '25.5 63.7' and max(R[0], key=lambda k: R[0][k] if k.startswith('highest in') else 0) == 'highest in the update' and mb(R0['highest']['forward']['borrowed']) == '25.5' and mb(R0['highest']['forward']['all']) == '69.9' and round(69.9 - 53.4, 1) == 16.5 and mb(5 * M) == '63.7' and round(25.5 - 6.4) == 19)
u = {(m['how'], m['adam']): m['highest'] for m in D['update']}; ok('update', [mb(u[k]['update']['all']) for k in (('ddp', 'foreach'), ('ddp', 'fused'), ('blocks', 'foreach'), ('blocks', 'fused'))] == ['606.4', '505.5', '252.7', '202.2'] and round(6 * 101.1, 1) == 606.6 and 252.7 < 5 * 101.1 / 2 < 252.8)
ok('kept', [P[f'kept {k}']['out'].split(': ')[1] for k in ('512 2 1', '512 4 1', '512 8 2')] == ['4.5 MB kept', '8.7 MB kept', '34.1 MB kept'] and round(8 * 2 * 2.1, 1) == 33.6)
one = 16 * 2048 * 2800 * 4 / 1e9; ok('3 billion', abs(12 * 2800 ** 2 * 32 - 3e9) < 2e7 and f'{one:.3f}' == '0.367' and f'{32 * one:.1f}' == '11.7' and round(60 + 11.7, 1) == 71.7 and round(25.5 + 11.7, 1) == 37.2 and round(13.5 + 11.7, 1) == 25.2 and round(32 - 25.2, 1) == 6.8 and 5 * 28 / 4 == 35 and 5 * 28 / 8 == 17.5)
ok('16 bits kept', mb(D['16 bits']['highest']['forward']['kinds']['kept for backward and at work']) == '17.1'); wr = D['written']; ok('written', [mb(x[k]) for x in wr for k in ('ddp', 'fsdp')] == ['12.8', '25.4', '19.1', '38.2'] and abs(wr[0]['ddp'] - M) < 5000 and [b for k, b in wr[0]['ddp, calls']] == [1051648, 11696128])
a4, a2 = D['again']; ok('without set_state_dict', a2['without set_state_dict, step size'] == 1e-3 and a2['without set_state_dict, saved step size by hand, steps 2, 3'] == a2['going on']); ok('A4 again', [mb(v) for v in a4.values()] == ['43.8', '48.5']); ok('loading', a2['parameters only, steps 2, 3'] == [3.167831, 3.138518] and a2['after load']['same memory'] and a2['after load']['step'] == 2 and a2['after set_state_dict, step size'] == 6e-4 and not a2['after get_state_dict']['parameters moved'] and a2['offload'].startswith('No CUDA') and a2['offload, not pinned'] == a2['plain'])
# 5 and 8: one run on two cards, speed.json; the two DDP times quoted from lesson 18
V = {(c['model'][:5], c['how']): c for c in json.load(open(H + '/speed.json'))['cases']}; v = lambda m, h, k='ms': V[m, h][k]; F2, B16, ONE = 'FSDP2', 'FSDP2, bfloat16', 'FSDP2, one piece'; pc100 = lambda a, b: round(100 * (a / b - 1))
for (m, h), c in V.items():
    d = m == 'small'; cells = f"{c['ms']:.{d + 1}f} {c['between steps'] / 1e6:,.{int(d)}f} {c['highest'] / 1e6:,.{int(d)}f}"; says({'DDP': 'DDP, 32-bit', F2: 'FSDP2, 32-bit', ONE: 'FSDP2, 32-bit, one piece', B16: 'FSDP2, 16-bit'}[h] + ' ' + cells)
ok('time and highest moment against DDP', [(pc100(v(m, F2), v(m, 'DDP')), pc100(v(m, F2, 'highest'), v(m, 'DDP', 'highest'))) for m in ('wider', 'small')] == [(14, -15), (57, -7)])
ok('quoted times', [f'{v("wider", h):.1f}' for h in (B16, F2, ONE)] == ['45.1', '120.3', '144.6'] and [f'{v("small", h):.2f}' for h in (ONE, F2, 'DDP')] == ['6.78', '7.57', '4.82'] and v('small', B16) > v('small', F2) and pc100(v('small', ONE), v('small', F2)) == -10)
big5 = 4 * 101078016; ok('between steps, 16 and 12 / 2 bytes', all(abs(v(m, 'DDP', 'between steps') / (4 * x) - 1) < .02 and all(abs(v(m, h, 'between steps') / (1.5 * x) - 1) < .02 for h in (F2, B16, ONE)) for m, x in (('wider', big5), ('small', M))) and mb(big5) == '404.3' and (round(4 * 404.3), round(3 * 404.3 / 2), round(3 * 404.3 / 8)) == (1617, 606, 152))
keeps = lambda T, width, blocks, B: 16 * T * width * 4 * blocks * B / 1e6; ok('kept, by hand', round(keeps(256, 1024, 8, 32)) == 4295 and mb(4 * (12 * 1024 ** 2 + 13 * 1024)) == '50.4' and 4295e6 > v('wider', F2, 'highest') / 2)
r5 = 4 * 404.3 / 2 + 4 * 50.4 + 4295 + 34; ok('rule on two cards', int(r5) == 5339 and pc100(r5 * 1e6, v('wider', F2, 'highest')) == 2 and pc100(v('small', F2, 'highest') / 1e6, 4 * 12.748 / 2 + 4 * 3.16 + keeps(64, 256, 4, 64) + 34) == 3); says('4 × 404.3 / 2 + 4 × 50.4 (a block) + 4,295 + 34 = 5,339 MB', 'needed 5,258 MB', 'The small GPT needed 3% more than the rule', '14% longer for a wider GPT, 57% for the small one. The highest moment fell by 15% and 7%', '14% longer than with DDP (wider GPT) and 57% (small GPT)', '14% longer than with DDP for a GPT with 404 MB of parameters, and 57% longer for one with 12.7 MB', '45.1 ms out of 120.3', '144.6 against 120.3 ms', '6.78 against 7.57 ms', '4.35 ms where we now have 4.82, 11% more', 'it gave 105.6', '4 × 404.3 = 1,617 MB against 3 × 404.3 / 2 = 606 MB', '3 × 404.3 / 8 = 152 MB', '16 × 256 × 1,024 × 4 bytes × 8 blocks × 32 windows = 4,295 MB')
T18 = os.path.join(H, '../../../distributed_pytorch/src/lesson18/speed.json')
if os.path.exists(T18): t18 = [c['two cards, B each'] for c in json.load(open(T18))['cases']]; ok("lesson 18's DDP", [f'{t18[0]:.2f}', f'{t18[1]:.1f}'] == ['4.35', '105.6'] and pc100(v('small', 'DDP'), t18[0]) == 11 and abs(v('wider', 'DDP') / t18[1] - 1) < .01)
# round 2: the card, the two sums of section 3, 16 bits
K = D['card']; k = {(m['how'], m['ranks'], m['width'], m['adam'], m['16 bits']): m for m in K['rank0.py']}; g = lambda how, n, a='foreach', w=512, low=False: k[how, n, w, a, low]
says('219.5 MB', '9.6 + 6.4 + 37.4 = 53.4 MB', '10.4 + 12.7 + 17.4 = 40.5 MB'); two = B0['way back, most borrowed']['block 2']['kinds']; b3 = B0['highest']['backward']
ok('section 3, sums', round(9.6 + 6.4 + 37.4, 1) == 53.4 and round(10.4 + 12.7 + 17.4, 1) == 40.5 and mb(b3['kinds']['kept for backward and at work']) == mb(37.35e6 + 1e4) and mb(two['kept for backward and at work']) == '17.4' and round((two['own parameters'] + two["own AdamW's memory"] + two['own slopes']) / 1e6, 1) in (10.3, 10.4))
for how, nr, rb, ru in (('ddp', 1, 573.5, 606.6), ('blocks', 2, 320.6, 252.75), ('blocks', 4, 219.5, 126.375)): m = g(how, nr); ok(f'card {how} {nr}', m['way back'] < rb and -.02 < ru / m['update'] - 1 < .02)
ok('card values', (g('blocks', 4)['way back'], g('blocks', 4)['update'], g('blocks', 2)['way back'], g('blocks', 2)['update'], g('ddp', 1)['way back'], g('ddp', 1)['update'], g('blocks', 2, 'fused')['update'], g('ddp', 1, 'fused')['update']) == (191.3, 126.3, 285.0, 255.8, 547.8, 613.4, 205.4, 511.8))
big = g('blocks', 4, w=2048); size = 1612.4; ok('large GPT', big['way back'] == 2400.2 and big['reserved'] == 3009.4 and abs(size + 4 * 12 * 2048 ** 2 * 4 / 1e6 + big['kept after forward'] + 34 - 2726) < 2)
one = K['one_rank.py']; F1 = one['fused, with the first model of 103.2 MB still there']; ok('one rank: 5 and 4 numbers', abs(one['foreach']['update'] / 103.2 - 5) < .03 and abs((F1['update'] - 103.2) / 103.2 - 4) < .03 and abs(one['foreach']['rest'] / 103.2 - 3) < .03)
ok('16 bits, 3 billion', 2.5 * .375 == .9375 and round(24 + .94 + 5.9, 1) == 30.8 and 32 - 30.8 < 3.2 and round(16 * 64 * 512 * 4 / 1e6, 1) == 2.1 and round(8 * 2 * 2.1, 1) == 33.6 and g('blocks', 4, low=True)['kept after forward'] == 17.2)
# Advanced
ok('A3', A['default']['gathers issued when block i runs'] == [2, 3, 4, 5] and A['two ahead']['gathers issued when block i runs'] == [4, 5, 5, 5]); ok('A5', A['HSDP']['number'] == 19 and A['HSDP']['own bytes'] == 6374400); ok('A6', [v['brought in'] for v in F['policy'].values()] == [25441280, 19095040, 12720640]); ok('A7', F['state_dict'] == {'calls': 0, 'calls, full': 53, 'names in the full one, by rank': [53, 0]}); ok('A8', A['FSDP2 to HSDP, largest difference'] == 0 and A['async: steps done before it ended'] == 1); ok('A2', A['meta']['own bytes'] == 3187200 and f"{A['meta']['loss after loading, step 1']:.6f}" == '3.187931'); ok('A9', A['FSDP1']['parameters it shows'] == 5)
print('\n'.join(bad)); print('checked', n, 'problems', len(bad)); sys.exit(bool(bad))
