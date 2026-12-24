"""Numbers and claims written in the text and the figures of lesson 7, against l7.json, the world's numbers, and by hand. usage: python -B lesson7/check_numbers.py"""
import html, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l7.json')); G, Q, B, S, R = D['programs'], D['proofs'], D['book'], D['seeds'], D['repair']; P = G['programs']; n = 0
raw = open(H + '/../../index.html').read(); W = open(H + '/../../../src/world/numbers.json').read()
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)))); sq = page.replace(' ', '')
def ok(c, what):
    global n; n += 1; assert c, what
def says(*ps):
    for p in ps: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
E = D['extra']; f3 = lambda v: f'{v:.3f}'; f4 = lambda v: f'{v:.4f}'; c = lambda v: f'{v:,}'
ok(G['torch'].startswith('2.16.0') and Q['transformers'] == '5.27.1' and all(G['world'].values()), 'versions, and the same model as the world'); ok(not [k for k, v in P.items() if 'error' in v], 'every program ran')
# the count by hand
C, V, T = 256, 43, 64; lin = lambda i, o: i * o + o; attn = lin(C, 3 * C) + lin(C, C); ff = lin(C, 4 * C) + lin(4 * C, C); block = 4 * C + attn + ff; p = G['parts']
ok((attn, ff, block) == (263168, 525568, 789760) == (p['blocks.0.attn'], p['blocks.0.mlp'], p['blocks.0']) and 4 * block + V * C + T * C + 2 * C == 3186944 == Q['right']['numbers'], 'count'); ok(4 * block + 66 * 0 + 65 * C + T * C + 2 * C == 3192576, 'book'); ok(12 * C * C + 13 * C == block, '12C2 + 13C')
says(*map(c, (197376, 65792, 263168, 262400, 525568, 789760, 3159040, 11008, 16384, 3186944, 3197952, 27904, 3192576))); ok(Q['tie']['numbers'] == 3197952 and Q['list']['numbers'] == 27904 == V * C + T * C + 2 * C and round(4 * block / 3186944 * 100) == 99, 'variants')
# LayerNorm by hand, first loss, softmax twice
v = [2, 4, 9]; m = sum(v) / 3; s = math.sqrt(sum((x - m) ** 2 for x in v) / 3); ok([round((x - m) / s, 2) for x in v] == [-1.02, -.34, 1.36] and round(s, 3) == 2.944, 'norm'); ok(f4(math.log(43)) == '3.7612' and f4(math.log(65)) == '4.1744', 'ln')
ok(round(-math.log(math.e / (math.e + 42)), 2) == 2.80 and round(math.e / (math.e + 42), 4) == .0608, 'floor')
st = {k: sorted(x) for k, x in Q['starts'].items()}; says(f"{f4(st['right'][0])} to {f4(st['right'][-1])}", f"{f4(st['start'][0])} to {f4(st['start'][-1])}"); ok(round(Q['right']['largest score'], 1) == 2.1 and round(Q['start']['largest score'], 1) == 214.2 and max(abs(x - math.log(43)) for x in st['right']) < .1, 'scores')
says(f4(Q['mask']['first loss']), f4(Q['softmax']['first loss']), *map(f4, Q['right']['by heart']), *map(f4, Q['softmax']['by heart']), '0.0010', '0.0158'); ok(f4(Q['mask']['by heart'][2]) == '0.0010' and f4(Q['heads']['by heart'][2]) == '0.0158', 'by heart')
# who moves
on = lambda k: [[x > 1e-5 for x in r] for r in Q[k]['map']]; A, M, X = on('right'), on('mask'), on('heads')
ok(all(A[i][j] == (j >= i) and M[i][j] and X[i][j] == (j >= i and i // 16 == j // 16) for i in range(64) for j in range(64)), 'maps'); ok(all(Q['right']['map'][i][j] == 0 for i in range(64) for j in range(i)), 'exactly equal')
# the table of proofs: first loss, count or slopes, peeking, by heart, copy
def row(k):
    q = Q[k]; ref = q['reference']; return [abs(q['first loss'] - math.log(43)) > .3, q['numbers'] != 3186944 or bool(q['no slope']), q['peeks'], k == 'heads', q['by heart'][2] > .1, isinstance(ref, str) or ref[1] > 1e-9]
tab = [[(x == 'found') for x in re.findall(r'<td class="[xk]">(.*?)</td>', t)] for t in re.search(r'sg-mx">.*?</table>', raw, re.S).group(0).split('<tr>')[2:]]
ok(tab == [row(k) for k in ('start', 'list', 'places', 'mask', 'softmax', 'heads', 'gelu')], 'table of proofs: ' + str(tab)); ok(row('right') == [False] * 6 and Q['places']['no slope'] == ['pos.weight'], 'the right one')
ok(all(Q[k]['moved by 0'] == list(range(16 if k == 'heads' else 64)) for k in ('start', 'list', 'places', 'mask', 'softmax', 'heads', 'gelu')), 'later places move')
# the copy
rf = Q['right']['reference']; ok(f'{rf[0]:.1e}' == '7.7e-07' and f'{rf[1]:.1e}' == '2.2e-15' and [f'{x:.2f}' for x in Q['mask']['reference'] + Q['heads']['reference']] == ['1.28', '1.28', '1.07', '1.07'], 'copy')
t = Q['reference, 20 cases']; ok(f'{t[0]:.1e}' == '8.3e-07' and f'{t[1]:.1e}' == '2.9e-15', '20 cases'); t = Q['reference, trained']; ok(f'{t[0]:.1e}' == '2.9e-06' and f'{t[1]:.1e}' == '5.3e-15' and round(t[2], 1) == 9.0, 'trained'); ok([f'{x:.1e}' for x in Q['gelu_new']] == ['1.7e-04'] * 2 and [round(x, 1) for x in Q['not turned']] == [1.2, 1.2] and Q['sdpa'][0] == 0 and f"{Q['sdpa'][1]:.1e}" == '2.0e-15', 'others')
ok([f'{x:.1e}' for x in Q['stages, heads'][1:]] == ['1.3e-01', '2.1e-01', '2.7e-01'] and Q['stages, heads'][0] == 0, 'stages'); ok(G['-100'], '-100'); ok(G['tensors'] == [52, 53], 'tie')
# the book
val = lambda k: list(B[k]['validation'].values()); ok(f4(val('right')[-1]) == '1.8765' and f4(val('mask')[-1]) == '0.0470' and f4(val('heads')[-1]) == '1.8273' and val('right')[-1] / val('mask')[-1] > 39.5, 'book'); a, b = B['right']['by place'], B['mask']['by place']; h = B['heads']['by place']
says(f'{sum(b[:63]) / 63:.4f}', f'{sum(a[:63]) / 63:.3f}', f'{a[63]:.3f}', f'{sum(b[:63]) / 63:.3f}', f'{b[63]:.3f}'); ok(round((63 * .0034 + 2.793) / 64, 3) == .047 and round(math.exp(-.047), 2) == .95, 'mean'); ok(max(a) == a[0] and all(h[i] > max(h[i - 1], h[i + 1]) for i in (16, 32, 48)), 'by place'); ok(b[63] > 2.3565, 'worse than the table')
ok(B['right']['steps'][0]['top'][0][0] == 't' and f"{B['right']['steps'][0]['top'][0][1]:.3f}" == '0.220' and B['right']['steps'][0]['drawn'] == 't' and B['right']['steps'][2]['drawn'] == 'o' and f"{B['right']['steps'][2]['p']:.3f}" == '0.082', 'draws')
ok(len(S['right']) == len(S['heads']) == 5 and max(S['heads']) < min(S['right']) and f4(S['right'][0]) == '1.8765', 'seeds: C lower in all five'); ok('0.5904' in W and '3.5511' in W and '2.3565' in W, 'world'); says('0.5904', '3.5511', '2.3565')
ok(all(f4(x) in json.dumps(R) for x in (4.0258, 6.6712, 2.2572, 2.1846)), 'repair'); ok(all(round(x / math.log2(math.e), 2) == y for x, y in ((.6, .42), (1.3, .90))), 'bits')
R1 = D['round1']; Lg = D['longer']; k_, v_ = [[1, 0], [0, 1], [1, 1]], [[10, 0], [20, 10], [30, 20]]; fit = [sum(a * b for a, b in zip((1, 2), k)) / math.sqrt(2) for k in k_]; sh = lambda f: [math.exp(x) / sum(map(math.exp, f)) for x in f]; w = sh(fit[:2])
ok([round(x, 2) for x in fit] == [.71, 1.41, 2.12] and [round(x, 2) for x in w] == [.33, .67] and [round(x, 2) for x in sh(fit)] == [.14, .28, .58] and [round(math.exp(x), 2) for x in fit[:2]] == [2.03, 4.11], 'one head by hand'); m = [sum(p * v[i] for p, v in zip(w, v_)) for i in (0, 1)]; ok([round(x, 1) for x in m] == [16.7, 6.7] == [round(x, 1) for x in R1['small example']['with'][1]], 'the mean, by hand and by the call')
u = R1['softmax twice']; ok(set(u['300']['says']) == {' ', 't'} and u['300']['right of 512'] == 126 and u['300']['least largest probability'] > .999 and u['1500']['loss'] == 3.5543 and abs(math.log(math.e + 42) - 126 / 512 - 3.5543) < 1e-3, 'stuck'); g0 = u['largest slope after 300 steps, and of the right model at the start']; ok(f'{g0[0]:.5f}' == '0.00003' and round(g0[1], 1) == .5, 'tiny slopes'); ok(round(R1['least possible loss']['A'], 4) == .0027, 'least loss')
ok(R1['no mask, last table 0'] == {'at the start': [[63], [0]], 'after one step': [64, 64]}, 'last table 0'); ok(max(R1['last 16']) < min(S['right']) and len(R1['last 16']) == 3 and R1['wrong way in and back'] and R1['four quarters'], 'short view'); says(f"{R1['gelu_new, trained'][0]:.4f}"); ok(R1['gelu_new, trained'][0] > .001, 'fails 0.001')
ok(all(len(Lg[k]) == 5 and [f4(r['600']) for r in Lg[k]] == [f4(x) for x in S[k]] for k in ('right', 'heads')) and [sum(c[t] < a[t] for a, c in zip(Lg['right'], Lg['heads'])) for t in ('600', '900', '1200', '3000')] == [5, 4, 2, 0], 'A against C, five seeds')
R2 = D['round2']; u = R2['softmax twice']; ok(u['after 300'][0] == 3.5543 and [round(f(u['after 300'][1:]), 2) for f in (min, max)] == [3.24, 3.49] and all(x > 2.8 for x in u['after 1500']) and round(u['largest slope at the start'], 3) == .012 and u['right of 512'][0] == 126, 'softmax twice, five seeds'); ok(round((126 * 2.8 + 386 * 3.8) / 512, 2) == 3.55, '3.55')
w = R2['needs']; ok(w['heads']['15'] == list(range(16)) and w['heads']['16'] == [16] and w['heads']['63'] == list(range(48, 64)) and all(w['right'][t] == list(range(int(t) + 1)) for t in w['right']), 'which places a place needs')
w = R2['list by heart']; ok(w['blocks unchanged'] and f4(w['loss']) == '0.0057' and set(w['learned']) == {'tok.weight', 'pos.weight', 'ln_f.weight', 'ln_f.bias'}, 'list by heart'); says('0.0057'); ok(R2['small example, who moves'] == {'right': {'0': [0, 1, 2], '1': [1, 2], '2': [2]}, 'wrong': {'0': [0, 1], '1': [1, 2], '2': [2]}}, 'small example'); ok([round(x, 2) for x in R2['gelu']] == [-.16, .84], 'gelu')
w = R2['last place, lengths 1 to 64']; behind = [t + 1 for t, (a, c) in enumerate(zip(w['right'], w['heads'])) if c > a]; print('C behind at the last place of', behind); ok(6 in behind, 'short texts')
says(f3(E['cut, heads']['last']['6']) + ', and A 1.909')
txt = open(H + '/../../../src/world/book.txt').read(); tail = txt[len(txt) * 9 // 10:]; nn_ = (len(tail) - 1) // 64 * 64; ok(abs(math.log(math.e + 64) - tail[1:nn_ + 1].count(' ') / nn_ - 4.0258) < 1e-4, 'the script with four mistakes says space at every place')
ok(max(abs(x - math.log(43)) for x in [Q[k]['first loss'] for k in Q if isinstance(Q[k], dict) and 'first loss' in Q[k] and k != 'start'] + [x[0] for x in E['start, no tie']]) < .3 and st['start'][0] - math.log(43) > 160, 'how far is too far')
# the text itself says it: tables typed by hand
say = lambda *c: says(' '.join(c))
for t in ('6', '32'): say(t + ' characters', f3(E['cut, right']['last'][t]), f3(E['cut, mask']['last'][t]))
ok(f4(E['cut, mask']['validation']) == '0.0470' and f3(E['cut, mask']['last']['64']) == f3(b[63]) and min(E['cut, mask']['last'][t] for t in ('6', '16', '32')) > math.log(65), 'cut'); z = sorted(x[0] for x in E['start, no tie']); says(f'{f4(z[0])} to {f4(z[-1])}', '52 tensors', '53 entries')
pl = lambda v, k: f'{v:.{k}f}'; say('A', pl(rf[0], 8), pl(rf[1], 15), 'rounding'); say("A, the copy with GPT-2's own gelu", *(pl(x, 5) for x in Q['gelu_new'])); say('B, no mask', *(pl(x, 2) for x in Q['mask']['reference'])); say('C', *(pl(x, 2) for x in Q['heads']['reference']), 'a mistake')
g = lambda x: f'{x:.1e}'; say('the largest of 20', *map(g, Q['reference, 20 cases'][:2])); say('scores up to 9.0', *map(g, Q['reference, trained'][:2])); say('the same attention call as ours 0', g(Q['sdpa'][1])); say("GPT-2's own setting", *map(g, Q['gelu_new'])); say("forgotten for attention's proj 1.2 1.2")
say('the same three blocks give', g(Q['stages, heads'][1]) + ',', g(Q['stages, heads'][2]), 'and', g(Q['stages, heads'][3])); lastv = lambda k: re.findall(r'\d+\.\d{4}', R[k])[-1]
say('nothing', lastv('as it is'), '1', lastv('then list'), '1 and 2', lastv('then softmax')[:4], '1, 2 and 3', lastv('then clear'), 'all four', lastv('then split'));
say('the blocks in a Python list 27,904'); say('the tie left out 3,197,952'); say('softmax twice', *map(f4, Q['softmax']['by heart']))
course = open(H + '/../../../src/world/world_draw.js').read(); ls = dict(re.findall(r'\{n:(\d+),title:.*?slogan:"(.*?)"', course)); says(*[ls[str(i)] for i in range(1, 8)]); ok('{n:15,title:"Fast attention' in course, 'lesson 15')
fig = open(H + '/../parts/51_js_sg_figs.js').read(); ok(all(x in fig for x in ('789760', '11008', '16384', '263168', '525568', '27,904')) and block * 4 + 27904 == 3186944, 'figures'); print(n, 'checks, all right')
