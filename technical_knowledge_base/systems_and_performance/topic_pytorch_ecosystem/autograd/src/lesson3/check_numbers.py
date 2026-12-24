"""Numbers and claims written in the text and in the figures of lesson 3, against l3.json and by hand. usage: python lesson3/check_numbers.py"""
import html, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l3.json')); P = D['programs']; n = 0
page = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(H + '/../../index.html').read(), flags=re.S)))
sq = re.sub(r'\s+', '', page)
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(re.sub(r'\s+', '', p) in sq, 'not on the page: ' + p)
near = lambda a, b, t=6e-5: abs(a - b) < t
same = lambda a, b, t=6e-5: len(a) == len(b) and all(near(p, q, t) for p, q in zip(a, b))
# the hand example worked out here, without PyTorch
E = [[1, 6, 3], [2, 1, 2], [3, 4, 1]]; X = [[2, 0, 0, 1], [0, 2, 0, 0]]; Y = [[0, 0, 1, 0], [2, 0, 0, 2]]
def run(T, X=X, Y=Y):
    pairs = [(a, b) for u, w in zip(X, Y) for a, b in zip(u, w)]; pr = [[math.exp(v) / sum(map(math.exp, r)) for v in r] for r in T]; G = [[0.] * 3 for _ in range(3)]
    for a, b in pairs:
        for c in range(3): G[a][c] += (pr[a][c] - (b == c)) / len(pairs)
    return sum(-math.log(pr[a][b]) for a, b in pairs) / len(pairs), G
T = [[math.log(v) for v in r] for r in E]; L, G = run(T)
ok(near(L, 1.300236, 1e-6) and near(L, D['loss'], 1e-6), 'loss'); ok(all(same(a, b) for a, b in zip(G, D['slopes'])), 'slopes'); up = [r[:] for r in T]; up[0][1] += .001; ok(near(run(up)[0], 1.300486, 1e-6), 'moved')
for h, v in ((.1, .2574), (.01, .2507), (.001, .2501)):
    up = [r[:] for r in T]; up[0][1] += h; ok(near((run(up)[0] - L) / h, v), h)
ok(near(6.006 / 10.006, .60024, 5e-6) and near(math.log(6.006 / 10.006) - math.log(.6), .0004, 5e-6) and near(math.log(1.0006), .0006, 5e-6) and near((4 * .0006 - .0004) / 8, .00025, 1e-12), 'by hand'); ok(sum(a == 0 for u in X for a in u) == 5, 'five places')
# one place there and back
ok(near(-math.log(.6), .5108) and near(-math.log(.601), .50916, 5e-6) and near(6.01 / 10.01, .6004, 5e-6) and near(-1 / .6 * .04, -.0667) and near(-1 / .6 * .04 * 6, -.4) and near((4 * .6 - .4) / 8, .25), 'chain')
# two steps without clearing
Q = D['two rounds']; g1 = G[0]; t1 = [a - 4 * g for a, g in zip(T[0], g1)]; T1 = [t1] + [[a - 4 * g for a, g in zip(T[i], G[i])] for i in (1, 2)]; l1, G1 = run(T1); st = [a + b for a, b in zip(g1, G1[0])]; t2 = [a - 4 * g for a, g in zip(t1, st)]
ok(near(l1, .8886) and same(G1[0], [-.0882, .0437, .0445]) and same(st, [-.2757, .2937, -.0180]) and same(t2, [1.8527, -.3831, 1.4208]) and near(t1[2], 1.3486), 'two steps'); ok(same(Q[1]['row after'], t2, 1e-5) and same(Q[1]['stored'], st, 1e-5), 'as PyTorch')
# halves
h0, h1 = run(T, X[:1], Y[:1])[1][0], run(T, X[1:], Y[1:])[1][0]; ok(same([v / 2 for v in h0], [-.1, .025, .075]) and same([v / 2 for v in h1], [-.0875, .225, -.1375]) and near(h0[0], -.2) and near(h1[0], -.175), 'halves')
# the two runs
A, B = D['runs']['cleared'], D['runs']['kept']; low = [i for i in range(300) if B[i] < A[i]]
ok([A[i] for i in (0, 1, 2, 10, 299)] == [3.7612, 3.6592, 3.5684, 3.1024, 2.1250] and [B[i] for i in (0, 1, 2, 10, 299)] == [3.7612, 3.6592, 3.4742, 2.8224, 4.1377], 'runs'); ok(near(math.log(43), 3.7612), 'ln 43'); ok(len(low) == 22 and low[0] == 2 and low[-1] == 28, low); ok(min(i for i in range(1, 300) if B[i] > 3.7612) == 190, '190')
s = D['kept']['sum of sizes, [new, stored]']['299']; ok(13.6 < s[1] / s[0] < 14.4, 'about 14 times'); ok(43 * 43 == 1849, 'scores')
for size, steps, a, b in D['sizes']:   # helped at 0.1, about level at 1, hurt at 10 and 30; after 4,000 steps it hurt at 0.1 and 1
    if (size, steps) == (1, 300): ok(max(abs(p - q) for p, q in zip(a, b)) < .1, 'level')
    else: ok(all((q < p) == ((size, steps) == (.1, 300)) and abs(p - q) > .15 for p, q in zip(a, b)), (size, steps))
ok([q[:2] for q in D['sizes']] == [[.1, 300], [1, 300], [10, 300], [30, 300], [.1, 4000], [1, 4000]], 'sizes')
O = D['optimizer']; ok(O['step() says'] == {'result': None} and O['skipped tensor unchanged'] and O['same as by hand'] and O['grad after zero_grad()'] is None, 'optimizer'); ok(D['sum, backward twice'] == [2, 2, 2], 'sum twice')
r = D['right guesses']; ok((r['table'], r["'h' after 'e' raised"], r["'s' after 'h' raised"]) == (.25, .25, .125) and r["row 'h'"][0] == r["row 'h'"][2], 'argmax'); ok(D['whole row raised by 0.5, change of the loss'] == 0, 'row')
m0, m1, gap = D['loss after a move of 0.000001, float32']; ok(m1 - m0 == gap and near(gap, 1.2e-7, 1e-9) and near(gap / 1e-6, .1192), 'one gap'); ok(D['gradcheck']['runs with the table unmoved, and with one score moved'] == [2, 18], '20 runs'); ok(D['the last number kept'] == 512, '512')
ok(near(math.log(10.006) - math.log(10), .0006, 5e-6) and near(1.3486 + 4 * .0180, 1.4206, 1e-9) and near(6 * math.exp(.001), 6.006, 5e-6), 'steps by hand')
# lost slopes, check, record
C = D['cut']; ok(C['nothing']['table'] is not None and near(C['nothing']['loss'], 1.3002), 'cut'); ok(P['lost']['out'].endswith('needs slopes: True False True True') and 'table  None' in P['lost']['out'], 'lost')
own = [abs(a - b) for r, w in zip(D['own slopes'], G) for a, b in zip(r, w)]; ok(near(min(own), .025) and near(D['worst of nine, 0.001, float32'], .0001, 5e-6), 'differences'); ok(D['gradcheck']['right'] is True and D['gradcheck']['runs of the function'] == 20 and 'Error' in D['gradcheck']['right, float32']['result'], 'gradcheck')
ok(2 ** -23 < 1.2e-7 and near(2 ** -23, 1.2e-7, 5e-9), 'float32 near 1.3')
R = D['record']; g = D['small GPT']; ok(R['1, recorded']['bytes'] == 96260 == 88064 + 4096 * 2 + 4 and 512 * 43 * 4 == 88064 and 512 * 8 == 4096 and R['100, recorded']['bytes'] == 9626000 and all(R[k]['bytes'] == 0 for k in R if 'recorded' not in k), 'bytes')
ok((g['parameters'], g['operations forward'] - 5, g['operations backward'] - 5, g['bytes kept beside the parameters'], g['bytes of the parameters']) == (3186944, 137, 290, 34769412, 12747776), 'small GPT'); ok(D['small GPT, 100 losses added up']['bytes kept beside the parameters'] == 3476941200 and 3.5e9 < D['small GPT, 100 losses added up']['growth of the process'] < 3.95e9, '3.5 GB')
ok(near(D['50 steps of 4, last loss']['right'], .6662) and near(D['50 steps of 4, last loss']['own'], 3.4303), '50 steps')
# Advanced
V = D['advanced']; ok(same(V['retain_grad, window 0, place 1'], [(.1 - 1) / 8, .6 / 8, .3 / 8]) and V['autograd.grad'][1] is None and same(V['eight losses with weights 1/8'], g1) and near(V['logarithm in float64: one side, both sides'][0], .250075, 1e-8) and near(V['logarithm in float64: one side, both sides'][1], .249999995, 6e-10), 'advanced')
W = V['AdamW, a step after clearing with']; ok(near(W['None'][1], .8990) and near(W['zeros'][1], .8311) and near(W['zeros'][0], .8990) and V['made under no_grad'] == [False, True] and V['enable_grad inside'] and V['frozen'] == [None, True] and not any(V['a marked tensor moved to another device or type is a leaf']), 'AdamW and marks')
says('1.300236', '0.000250', '3,186,945', '22 of 27', 'At step 190', '14 times', '1,849', '96,260', '9,626,000', '34,769,412', '34.8 MB', '3.5 GB', '0.6662', '3.4303', '2.4660', '−0.0180', '0.8886', '0.249999995', '0.8311')
# what the figures draw
fig = open(H + '/../parts/51_js_ag_figs.js').read()
arr = lambda name: json.loads(re.sub(r'(?<![\d])\.', '0.', re.search(name + r'=(\[\[.*?\]\])', fig).group(1)))
ok(all(same(a, b) for a, b in zip(arr(',S'), T)) and all(same(a, b) for a, b in zip(arr(',D'), G)), 'tables in the figure'); ok('[-.1,.025,.075],[-.0875,.225,-.1375],[-.1875,.25,-.0625]' in fig, 'halves in the figure')
ok([round(-math.log10(m[0])) for m in D['moves'][1:]] == [1, 2, 3, 4, 5, 6, 7] and near(D['moves'][5][1], .2503) and abs(D['moves'][6][1] - .25) > .1, 'float32 loses it below 0.00001')
q = D['new slopes against the stored sum, by size, steps 1 to 3 and 100 to 299']; ok(round(100 * (1 - q[0][0])) == 93 and round(100 * q[0][1]) == 55 and all(v[0] < .1 and .5 < v[1] < .6 for v in q), q); says('93% of the new slopes', '55% had the opposite sign and 45%')
q = D['limit, move 0.001']; ok([k for k, (a, b) in enumerate(q['float32']) if a > b] == [5] and near(q['float32'][5][0], .000068, 6e-7) and near(q['float32'][5][1], .000060, 6e-7) and all(a < b for a, b in q['float64']), 'the limit')
ok(D['own slopes'][0][1] + 1 / 8 < 1e-6 and D['own slopes'][1][2] == 0 and near(.25 / 6, .0417), 'own by hand'); ok(P['chain']['out'].split('\n')[4] == 'True False', 'inherit')
ok(D['torch'] == '2.16.0+cu132', 'version'); print(n, 'checks, all right')
