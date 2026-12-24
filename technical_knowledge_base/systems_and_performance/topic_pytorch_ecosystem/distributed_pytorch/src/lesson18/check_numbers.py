"""Numbers and claims written in the text and in the figures of lesson 18, against l18.json and by hand. usage: python3 lesson18/check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l18.json')); P = {k: v.get('out') for k, v in D['programs'].items()}; n = 0
page = re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', open(H + '/../../index.html').read().split('id="t-read"')[1].split('id="t-adv"')[0])))
fig = open(H + '/../parts/51_js_dd_figs.js').read()
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(re.sub(r'\s+', '', p) in page, 'not on the page: ' + p)
def lines(p): return set(P[p].split('\n'))
# puzzle and repair
ok(lines('puzzle') == {'rank 0, step 0: the sum is 1', 'rank 1, step 0: the sum is 1', 'rank 0, step 1: the sum is 31', 'rank 1, step 2: the sum is 31'}, 'puzzle'); ok(10 + 21 == 31 and 20 + 21 == 41, 'by hand')
ok(D['programs']['puzzle']['line of rank 0'] == [next(i for i, l in enumerate(open(H + '/code/puzzle.py'), 1) if 'all_reduce' in l)], 'the error names all_reduce'); ok(D['facts'][0]['timeouts, minutes'] == [30, 10], 'timeouts')
ok({l[-3:].split()[-1] for l in lines('fixed')} == {'1', '10', '41'}, 'fixed'); ok({'rank 0, call 2: add up, step 1', 'rank 1, call 2: add up, step 2', 'rank 0, call 3: add up, step 2'} <= lines('find') and len(lines('find')) == 5, 'find')
ok(D['files the recorder wrote on a gloo timeout'] in (0, [], '0'), 'recorder and gloo')
# all-reduce, mean
ok(all(l.endswith('[11.0, 22.0, 43.0]') for l in lines('allreduce')), 'all-reduce'); ok([1 + 2 + 6, 0 + 5 + 1] == [9, 6], 'check yourself')
c = {'e': .1, 'h': .6, 's': .3}; r = []
for now, nxt in (('seeh', 'eehe'), ('esee', 'sees')): r.append([round(sum(c[k] - (b == k) for a, b in zip(now, nxt) if a == 'e') / 4, 4) for k in 'ehs'])
m = [(a + b) / 2 for a, b in zip(*r)]; ok(r == [[-.2, .05, .15], [-.175, .45, -.275]] and [round(v, 4) for v in m] == [-.1875, .25, -.0625], r)
for k in (0, 1): ok(f"rank {k}: row 'e' alone {r[k]}, mean [-0.1875, 0.25, -0.0625]" in lines('mean_slopes'), 'mean_slopes')
says('−0.1875 0.25 −0.0625', '(−0.9 + 0.1) / 4 = −0.8 / 4 = −0.2'); ok('[-.2,.05,.15]' in fig and '[-.175,.45,-.275]' in fig and '[-.1875,.25,-.0625]' in fig, 'figure, mean'); ok((3 * 1 + 3) / 4 == 1.5, 'unequal shares')
# shares
S = {(int(a), int(b)): sum(json.loads(t), []) for a, b, t in re.findall(r'epoch (\d), rank (\d): (.*)', P['sampler'])}; deal = json.loads('[' + re.search(r'DEAL=\[(.*?)\]', fig)[1] + ']')
ok(deal[::2] == S[0, 0] and deal[1::2] == S[0, 1] and deal[0] == deal[7] == 4 and set(deal) == set(range(7)), 'dealt'); ok(S[0, 0] != S[1, 0] and D['sampler without set_epoch'][0] == D['sampler without set_epoch'][1] == [S[0, 0], S[0, 1]], 'set_epoch')
F = D['facts']; ok(F[0]['both the same part, equal to one process with 4 windows'] and F[0]['both the same part']['last loss'] == F[1]['both the same part']['last loss'], 'same part')
# DDP
for l in ('weights at first   [-0.0053, 0.3793]', 'weights in DDP     [-0.0053, 0.3793]', 'loss               0.5675', 'own slopes         [1.5067, 3.0134]', 'slopes in .grad    [-0.4323, 1.9019]', 'weights after step [0.0947, 0.2789]'): ok('rank 0: ' + l in lines('copies'), l)
for l in ('weights at first   [0.3643, -0.3121]', 'weights in DDP     [-0.0053, 0.3793]', 'loss               0.1562', 'own slopes         [-2.3712, 0.7904]', 'slopes in .grad    [-0.4323, 1.9019]', 'weights after step [0.0947, 0.2789]'): ok('rank 1: ' + l in lines('copies'), l)
says('−0.0053, 0.3793 0.3643, −0.3121', '0.5675 0.1562', '−0.4323, 1.9019 −0.4323, 1.9019', '0.0947, 0.2789 0.0947, 0.2789')
G = D['gpt']; size = lambda c: [x[1][0][0] for x in c if x[0] == 'all_reduce']; first, later = G['calls of the first three steps'][0], G['calls of the first three steps'][2]
ok(size(first) == [3186944] and [4 * s for s in size(later)] == [1051648, 11696128] and sum(size(later)) == 3186944, 'buckets'); ok(len(later) == 2 and G['parameters'] == 52, 'two calls')
ev = G['events of step 1']; i = next(k for k, x in enumerate(ev) if x[0] == 'sent'); ok(i == 4 and ev[i][2:] == [1051648, 4], 'first bucket after 4 tensors'); says('1,051,648', '11,696,128', '3,186,944', '1,048,576', '26,214,400'); ok(F[0]['bucket caps, bytes'] == [1048576, 26214400], 'caps')
ok([len(G[k]) for k in ('4 pieces, no_sync off', '4 pieces, no_sync for 3')] == [8, 2] and G['largest difference of a slope'] < 2.45e-7 and round(G['largest slope'], 2) == 2.23, 'no_sync'); says('8 all-reduces without it and 2 with it')
E = D['equal']; ok(E['copies equal to the last bit after how many steps'] == 1000 and E['largest gap of the table'] < 9.55e-7, 'equal'); says('0.00000095')
M = [f['model called instead of ddp'] for f in F]; ok([round(x['validation'], 4) for x in M] == [2.358, 2.3602] and not M[0]['copies equal at the end'], 'model instead of ddp'); says('2.3580 and 2.3602'); ok(F[0]['names, ddp'] == ['module.table'], 'names')
# script
for l in ('rank 0, step 499: my loss 2.3451, mean of all 2.2853', 'rank 1, step 499: my loss 2.2255, mean of all 2.2853', 'validation 2.3586', 'rank 0, step 999: my loss 2.4156, mean of all 2.3784', 'rank 1, step 999: my loss 2.3412, mean of all 2.3784', 'validation 2.3565'): ok(l in lines('train_ddp'), l)
ok(P['one'] == 'step 499: loss 2.2853\nvalidation 2.3586\nstep 999: loss 2.3784\nvalidation 2.3565', 'one process'); says('2.3451 2.2255 2.2853 2.2853', '2.4156 2.3412 2.3784 2.3784')
ok(any('RuntimeError' in x for x in D['rank 0 measures alone']['ddp']) and not any('Error' in x for x in D['rank 0 measures alone']['model']), 'buffers')
# a layer without a slope
U = D['unused']; e1 = 'Expected to have finished reduction in the prior iteration'; ok(all(any(f'rank {r}: step 1' in x and e1 in x for x in U['none, no']) for r in (0, 1)), 'both'); ok(any('rank 1: step 1' in x and e1 in x for x in U['rank0, no']) and any('rank 0: step 0' in x and 'Timed out' in x for x in U['rank0, no']), 'one'); ok(not any('Error' in x for k in ('none, find', 'rank0, find') for x in U[k]), 'find')
X = D['extra']; ok(X['after 20 steps'] and X['optimiser loaded on every rank'] and not X['optimiser loaded on rank 0 only'] and not X['a weight changed by hand on rank 1'] and X['10 items, 4 ranks'] == {'False': [3] * 4, 'True': [2] * 4}, 'extra')
ok({l.split('mean of all ')[1] for l in lines('train_ddp, 4 ranks') if 'mean' in l} == {'2.2853', '2.3784'} and {'validation 2.3586', 'validation 2.3565'} <= lines('train_ddp, 4 ranks'), '4 ranks'); ok('rank 1: step 0 done' in P['unused'] and any(e1 in x for x in D['programs']['unused']['errors']), 'unused.py')
# the wrapper in one step, no_sync, BatchNorm, sum against mean, a bad batch, the end of the puzzle
V = D['mech']; L, U1 = [v['rank 1 is a second late'] for v in V], [v['layer 1 left out on both ranks'] for v in V]
ok(L[0]['calls'] == ['all_reduce'] * 4 and max(L[0]['rank 0 has its slopes after, s']) < .1 and .95 < L[0]['backward returns after, s'] < 1.05, 'backward waits at its end'); ok(all(len(u['calls']) == 2 and u['backward returns after, s'] < .1 and not any(u['slopes are the mean']) for u in U1) and not all(V[0]['copies equal after the update with a layer left out']), 'an unfinished step')
ok([V[0][f'no_sync: forward {f}side, backward {b}side'] for f in ('out', 'in') for b in ('out', 'in')] == [4, 4, 0, 0], 'the switch'); ok(V[0]['BatchNorm, mean of the slopes against the whole batch']['largest gap'] > .1 and 'broadcast' in V[0]['BatchNorm, pieces inside no_sync'][0], 'BatchNorm')
z = V[0]['slopes twice as large, distance moved']; ok(abs(z['AdamW'] - 1) < 1e-3 and z['plain'] > 1.9, 'sum'); ok({f'rank {r}: {t}' for r in (0, 1) for t in ('step 0 done', 'all skip step 1', 'step 2 done')} == lines('skip'), 'skip'); ok(any('Connection closed by peer' in x for x in D['puzzle, normal limit, rank 1 does not wait']), 'puzzle without the wait')
ok(round((3.0134 + .7904) / 2, 4) == 1.9019 and round((1.5067 - 2.3712) / 2, 4) in (-.4323, -.4322) and round(.3793 * (1 - .1 * .01) - .1, 4) == .2789, 'two weights by hand'); says('1.5067, 3.0134 −2.3712, 0.7904', '(0.1 − 0.9 + 0.1) / 4 = −0.7 / 4 = −0.175')
hw = json.load(open(H + '/../../../../topic_hardware/connecting_gpus_in_a_node/src/runs/l8_ddp.json')); a, b = hw['rows']; ms = lambda q: round(1e3 * q['s_per_step']['median'], 1)
ok([ms(a['local']), ms(a['ddp']), ms(b['local']), ms(b['ddp'])] == [30.0, 114.3, 95.9, 180.4] and round(1e3 * hw['grad_allreduce']['s_per_call']['median']) == 81 and hw['environment']['torch'].startswith('2.15.0') and round(hw['grad_bytes'] / 1e6) == 988, 'hardware course')
ok(round(32 * 95.9) == 3069 and round(16 * 95.9 + 180.4 - 95.9) == 1619 and round(3069 / 1619, 2) == 1.90, '32 pieces'); says('3,069 ms', '1,619 ms', '1.90 times')
Z = D['shares']; w, sm = Z['buckets, wider GPT'], Z['buckets, small GPT']; ok(len(w) == 13 and round(100 * w[-1] / sum(w), 1) == 4.5 and sum(w) == 404312064 and round(100 * sm[-1] / sum(sm)) == 92 and len(sm) == 2, 'buckets of both models'); says('13 buckets', '4.5%', '92%')
ok(.24 < Z['unequal shares, slopes off by, as it is'] < .255 and Z['unequal shares, slopes off by, repaired'] < 1e-6, 'unequal shares under DDP'); T = D['DETAIL']; ok(all(len(T[k]['said']) == 2 and all('Detected mismatch between collectives on ranks' in x for x in T[k]['said']) for k in ('kind', 'shape')) and T['ddp']['segmentation fault'], 'DETAIL'); ok('rank 1, step 2: the sum is 31' in P['puzzle, TORCH_DISTRIBUTED_DEBUG=DETAIL'], 'DETAIL and the puzzle')
ok(lines('compare') == {'rank 0: equal True', 'rank 1: equal True', 'rank 1: equal False'}, 'compare'); ok(round(-.0053 + .3793 * 2, 4) == .7533 and round(2 * .7533 * 2, 3) == 3.013, 'slope by hand')
# speed
ok(round(4 * 3186944 / 1e6, 1) == 12.7 and round(4 * 101078016 / 1e6) == 404, 'bytes'); ok(round(2 * 30.0 / 114.3, 2) == .52 and round(2 * 95.9 / 180.4, 2) == 1.06, 'hardware'); says('2 × 30.0 / 114.3 = 0.52', '2 × 95.9 / 180.4 = 1.06', 'about 84 ms')
if os.path.exists(H + '/speed.json'):
    C = json.load(open(H + '/speed.json'))['cases']
    for k, p, b in zip(C, (3186944, 101078016), (64, 32)): ok(k['parameters'] == p and k['B'] == b, 'speed.json')
    o, two, half, no, ex = ('one card, B', 'two cards, B each', 'two cards, B/2 each', 'two cards, B each, no exchange', 'the exchange alone'); s, g = C
    ok((round(g[no], 1), round(g[ex], 1), round(g[no] + g[ex], 1), round(g[two], 1), round(g[two] - g[no], 1)) == (104.3, 31.6, 135.9, 105.6, 1.3) and round(.045 * g[ex], 1) == 1.4 and round(2 * g[o] / g[two], 2) == 1.91 and round(g[o] / g[half], 2) == 1.66, 'wider GPT on two cards')
    ok((round(s[no], 2), round(s[ex], 2), round(s[no] + s[ex], 2), round(s[two], 2), round(s[half], 2), round(s[o], 2)) == (3.26, 1.03, 4.29, 4.35, 3.46, 3.10), 'small GPT on two cards'); says('104.3 + 31.6 = 135.9 ms', '3.26 + 1.03 = 4.29 ms', '1.91 times', '1.66 times', '3.46 against 3.10 ms')
else: print('speed.json is missing: section 8 shows "open"')
ok(D['torch'].startswith('2.16.0'), 'version'); print(n, 'checks, all right')
