"""The lesson's numbers and code against their sources (Reading tab). Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" written in digits is worked out again; 2. every table is compared with the hand-worked batch or out/numbers.json (compute.py); 3. the printed code is run again.
The Advanced tab has its own checks: check_core.mjs with recompute.py."""
import contextlib, html, io, json, os, re, sys
os.environ['CUDA_VISIBLE_DEVICES'] = ''; sys.dont_write_bytecode = True
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, '../index.html')).read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]; s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)
N = json.load(open(os.path.join(H, 'out/numbers.json'))); B = json.load(open(os.path.join(H, 'out/blocks.json'))); text = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip().replace('−', '-')
page = text(re.sub(r'<(?=/?(?:p|li|td|th|tr|h\d)\b)', ' <', s)); rows = [[text(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s, flags=re.S)]; bad = 0; n = 0


def so(ok, what):
    global bad, n
    n += 1
    if not ok: bad += 1; print('WRONG', what)


def row(*c): so(any(r[:len(c)] == [str(x) for x in c] for r in rows), ('row', c))
def has(*t): [so(x in page, ('text', x)) for x in t]


num = r'-?\d+(?:\.\d+)?'
for m in re.finditer(rf'(?<![\w.×÷/(+-] )(?<![\w.(√-])((?:-?\()?{num}\)?(?: [×÷+-] \(?{num}\)?)+(?: [×÷+-] \(?{num}\)?)*) = ({num})', page):
    e = m[1].replace('×', '*').replace('÷', '/')
    if e.count('(') != e.count(')'): continue
    d = len(m[2].partition('.')[2]); so(abs(eval(e) - float(m[2])) <= .5 * 10 ** -d + .0006, (m[0], eval(e)))
A = np.array([[1, 0], [0, 1], [-.8, .6], [.6, -.8]]); P = np.array([[.8, .6], [.6, .8], [-.6, .8], [0, -1]]); S = A @ P.T; g = lambda v: f'{v + 0:.2f}'.rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 1e-9 else f'{v:.2f}'.rstrip('0').rstrip('.')
for i, a in enumerate(('(1, 0)', '(0, 1)', '(-0.8, 0.6)', '(0.6, -0.8)')): row(f'message {i + 1} {a}', *map(g, S[i]))
soft = lambda r: np.exp(r) / np.exp(r).sum()
for T in (1, .5, .1): q = soft(S[0] / T); row(f'q at T = {T}', *[f'{v:.3f}' for v in q], f'{-np.log(q[0]):.3f}')
q = soft(S[0]); has(*[f'{v:.3f}' for v in np.exp(S[0][:3])], f'{np.exp(S[0]).sum():.3f}'[:4], f'{-np.log(.25):.3f}'); f2 = lambda k: 2.718281828 / (2.718281828 + k / 2.718281828); so(round(f2(3), 3) == .711 and round(f2(63), 3) == .105, 'cap'); has('0.711', '0.105')
M = {k: v['mean'] for k, v in N['right of eight, similarity same problem, different problems'].items()}; d2 = lambda v: f'{v:.2f}'
row('before training', d2(M['untrained'][1]), d2(M['untrained'][2])); row('trained on partners only', f"{M['pull'][1]:.4f}", f"{M['pull'][2]:.3f}"); row('trained with InfoNCE', d2(M['T0.1'][1]), d2(M['T0.1'][2]))
so(N['last loss']['pull']['highest'] <= -.9999, 'loss of pull only'); Z = N['i paid twice: with two charges on my card, with i cannot log in']; so([d2(v) for v in Z['untrained']['mean'] + Z['T0.1']['mean']] == ['0.37', '0.64', '0.86', '-0.18'], 'the puzzle pair'); has('from 0.37 before training to 0.86', 'from 0.64 to -0.18')
up = lambda v: int(100 * v + .5 + 1e-9); so(M['T0.1'][0] == 1 and up(N['wording in no training pair: nearest known message has the same problem']['mean']) == 15, '100 and 15')
so(all(M[f'T{t}'][0] == 1 for t in (.02, .1, .5, 2)), 'temperatures')
Q = N['twenty starts: right of eight, partners, different problems, the two most similar problems']
for k in ('3', '15', '63'): q = Q[k + ' strangers']; row(k, f"{100 * q['mean'][0]:.1f}%", f"{up(q['lowest'][0])}% to {up(q['highest'][0])}%", d2(q['mean'][1]))
has(f"its hit rate is {up(Q['3 strangers, 200 pairs read']['mean'][0])}%"); so(2 <= 100 * (Q['63 strangers']['mean'][0] - Q['3 strangers']['mean'][0]) < 3, '2 to 3 points')
UL = N['without labels: partners, messages at random, share of random pairs above 0.9, directions that carry the spread, directions above 1%, numbers with half the spread, mean spread']
for l, k, k2 in (('pull only', 'pull', 'pull'), ('pull and price for spread', 'spread', 'spread'), ('InfoNCE', 'InfoNCE', 'InfoNCE')): q = Q[k]; row(l, f"{q['mean'][1]:.3f}", d2(UL[k2]['mean'][1]).replace('-0.00', '0.00')); so(q['mean'][0] > .99, 'hit rate near 100% ' + l)
two_ = lambda k: [d2(Q[k][w][3]) for w in ('mean', 'lowest', 'highest')]; so(two_('spread') == ['0.97', '0.74', '1.00'] and two_('full') == ['-0.02', '-0.08', '0.04'] and two_('InfoNCE')[0] == '0.23', 'two closest problems'); has('0.97 without it (0.74 to 1.00) and -0.02 with it (-0.08 to 0.04); InfoNCE had 0.23')
for l, v, sp, p in (('collapsed', [.5] * 4, '0', '1'), ('it varies', [.3, -.3, .3, -.3], '0.3', '0')): row(l, *[f'{x:g}' for x in v], sp, p); so(abs(np.std(v) - float(sp)) < 1e-9 and abs(max(0, 1 - np.std(v) / .25) - float(p)) < 1e-9, ('price', l))
adv = text(open(os.path.join(H, 'parts/30_tab_adv_c.html')).read()); so([f"{UL[k]['mean'][3]:.1f}" for k in ('spread', 'weight 0.1', 'weight 0.4', 'InfoNCE', 'pull')] == ['2.2', '6.9', '13.4', '5.1', '3.5'] and [d2(UL[k]['mean'][0]) for k in ('weight 0.1', 'weight 0.4', 'weight 2')] == ['0.99', '0.37', '0.66'] and all(x in adv for x in ('0.99, 0.37 and 0.66', '2.2 with the variance term alone and 6.9', 'gave 13.4', 'run 5.1', 'encoder 3.5')), 'Advanced: what to print without labels')
so(Q['pull']['mean'][0] > .99 and up(N['labels']['problem']['collapsed, nearest'][0]['mean']) == 74, 'what the collapsed encoder has left')
so([d2(M[k][2]) for k in ('T0.02', 'T0.1', 'T0.5', 'T2')] == ['0.74', '-0.08', '-0.14', '-0.14'], 'strangers by temperature'); so(f"{M['pull, 50 steps'][2]:.3f}" == '0.993', 'collapse after 50 steps'); w = N['wording in no training pair: nearest known message has the same problem']; so(w['lowest'] == 0 and up(w['highest']) == 51, 'new wording, range')
so(d2(M['masked'][1]) == '0.89', 'hidden partners out')
h2 = .5 ** .5; same = np.full((4, 2), h2); two = np.array([[1, 1], [-1, -1], [1, 1], [-1, -1]]) * h2; four = np.array([[1, 1], [-1, 1], [1, -1], [-1, -1]]) * h2
def parts(Z): c = Z - Z.mean(0); K = (c / h2).T @ (c / h2) / 4; return -(Z * Z).sum(1).mean(), np.maximum(0, 1 - Z.std(0) / h2).mean(), ((K - np.diag(np.diag(K))) ** 2).sum() / 2
for Z, want in ((same, (-1, 1, 0, 0)), (two, (-1, 0, 1, -.9)), (four, (-1, 0, 0, -1))): p = parts(Z); so(np.allclose([*p, p[0] + p[1] + .1 * p[2]], want), ('three encoders', p))
so(sum(r[1:] in (['-1', '1', '0', '0'], ['-1', '0', '0.1 × 1', '-0.9'], ['-1', '0', '0', '-1']) for r in rows) == 3, 'the table of three encoders')
E = N['hidden word, examples']; so(E['my ___ is late'][0][:1] == ['parcel'] and [d2(x[1]) for x in E['my ___ is late'][:6]] == ['0.20', '0.20', '0.17', '0.15', '0.14', '0.13'], 'products'); so(f"{E['you took the ___ two times'][0][1]:.3f}" == '0.998' and E['i ___ twice'][0][1] == .9997, 'sure words'); G = N['hidden word']; so([d2(G[k]['mean']) for k in ('loss, always the overall shares', 'loss')] == ['4.24', '0.11'] and f"{G['share of hidden words that are products']['mean']:.3f}" == '0.057' and d2(G['product: loss']['mean']) == '1.88', 'loss of a constant answer'); so(N['different messages'] == 77, '77')
for t in ('problem', 'product'):
    for who, l in (('probe', 'probe on the embeddings'), ('last first', 'fine-tuned, last layer first'), ('finetune', 'fine-tuned, all at once'), ('scratch', 'from scratch'), ('counts', 'word counts')): row(l, *[up(q['mean']) for q in N['labels'][t][who]])
row('probe on the collapsed encoder of section 2', *[up(q['mean']) for q in N['labels']['problem']['collapsed']])
e = np.exp(1) / (np.exp(1) + 127); so(f'{e:.3f} {-np.log(e):.1f}' == '0.021 3.9', 'the loss for 128 at T = 1'); q = np.exp(S[0] / .1); q /= q.sum(); so(d2(q[1] / .1) == '1.19' and f'{q[3] / .1:.3f}' == '0.003' and round(np.exp(2.5)) == 12 and round(np.exp(10)) == 22026, 'pushes and leads'); so(up(1 - (7 / 8) ** 10) == 74 and up((7 / 8) ** 10) == 26, 'a missing problem')
hv = N['labels, share of test messages whose answer was among the labels']['problem'][0]; pb = N['labels']['problem']['probe'][0]; so(all(hv[k] == pb[k] for k in ('mean', 'sd', 'lowest', 'highest')), 'the probe names every problem it has a label for')
u, hd, k, ot = N['InfoNCE before the first step: pull on the partner, push on all hidden partners together, how many hidden, push on all others']['mean']; so([d2(u), d2(hd), f'{k:.1f}', d2(ot), d2(u - hd), d2(hd / k)] == ['0.99', '0.43', '8.3', '0.56', '0.56', '0.05'], 'pushes at the start')
L = N['last layer first: right on new messages; after its time alone: right on the labels, loss on the labels']; z = L['product, 30 labels, small steps']['mean']; so([up(z[0]), up(z[1]), d2(z[2]), up(L['product, 30 labels, full steps']['mean'][0]), d2(L['product, 30 labels, loss of the random last layer']['mean'][0])] == [63, 98, '0.18', 68, '2.46'], 'why last layer first loses'); so(M['pull'][0] > .99, 'hit rate after collapse, five starts')
W = N['weight of the price for moving together: right of eight, partners, different problems, the two most similar problems']; so(W['0.1']['mean'][3] < min(W['0.4']['mean'][3], W['2']['mean'][3]) and W['0.1']['mean'][1] > max(W['0.4']['mean'][1], W['2']['mean'][1]), 'weight 0.1 is the best of three')
has('full steps for the encoder it is 74%', 'partners end at 0.96 and different problems at 0.74', '98% of the 30 training messages', 'it is 68%', '47 against 38, 89 against 82', 'gets 30% where one on a good encoder gets 74%'); so(d2(M['T0.02'][1]) == '0.96', 'partners at T = 0.02'); so([d2(W[k]['mean'][3]) for k in ('0.1', '0.4', '2')] == ['-0.02', '0.20', '0.49'], 'three weights')
X = N['InfoNCE before the first step: strangers with the very wording of the message, push on them, partners with it, push on the other hidden partners, how many']['mean']; so(X[2] == 0 and X[1] > .8 * hd and up(L['problem, 10 labels, full steps']['mean'][0]) == 74, 'same wording; the order')
row('0.99', '0.05', '0.43')
Y = N['labels']['product']; so(all(a['mean'] >= max(b['mean'], c['mean']) for a, b, c in zip(Y['scratch'], Y['finetune'], Y['last first'])), 'product: from scratch at least as good as fine-tuning at every size')
src = open(os.path.join(H, 'build_it.py')).read().split('\n# --- end')[0]; sys.path.insert(0, os.path.join(H, '../../src/world')); G = {}
for part in src.split('\n# --- ')[1:]:
    k, code = part.split('\n', 1); f = io.StringIO()
    with contextlib.redirect_stdout(f): exec(code, G)
    so(f.getvalue().rstrip('\n') == B['b' + k]['out'] and code.rstrip('\n') == B['b' + k]['code'], 'code block ' + k); so(text(html.escape(B['b' + k]['out'])) in page, 'output on the page ' + k)
miss = set(G['problem'](G['new'])) - set(G['problem'](G['labelled'])); so(sum(p in miss for p in G['problem'](G['new'])) == 129 and len(miss) == 1, ('the 129 missed', miss))
print(n, 'checks,', bad, 'wrong'); sys.exit(bad > 0)
