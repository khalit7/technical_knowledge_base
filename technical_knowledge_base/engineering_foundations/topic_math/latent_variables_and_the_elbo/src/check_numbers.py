"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. every "a × b + c × d = e" chain written in digits in the Reading tab is worked out again, at its printed precision;
2. numbers of the world's numbers.json and of out/numbers.json are formatted and must be in the Reading tab (or the Advanced tab);
3. facts that the text states in words are asserted; the printed code is rerun and its output must be the real one."""
import contextlib, html, io, json, math, os, re, sys
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../src/world')); sys.path.insert(0, H); sys.dont_write_bytecode = True
full = open(os.path.join(H, '../index.html')).read()
def flat(cut):
    raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', cut, flags=re.S)
    s = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))
    return raw, re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', s).replace('−', '-'))
raw, page = flat(full[full.index('id="t-read"'):full.index('id="t-adv"')]); _, adv = flat(full[full.index('id="t-adv"'):full.index('id="t-more"')])
load = lambda f: json.load(open(os.path.join(H, f)))
world = {k: v['value'] for k, v in load('../../src/world/numbers.json')['by_hand'].items()}; N = load('out/numbers.json'); B = load('out/blocks.json')
bad = 0; done = dict(chains=0, numbers=0, facts=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?(?:/\d+)?²?\)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.(×÷+/-])({num}(?: [×÷+-] {num})+) = (-?\d+(?:\.\d+)?(?:/\d+)?)(?!\d|\.\d| [×÷+-])', line):
        if line[:m.start()].rstrip()[-1:] in tuple('×÷+-/√'): continue
        v = eval(re.sub(r'(\d+)/(\d+)', r'(\1/\2)', m.group(1)).replace('²', '**2').replace('×', '*').replace('÷', '/')); w = eval(m.group(2)); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
        if abs(v - w) > (1e-9 if '/' in m.group(2) else .5 * 10 ** -d + 1e-9): fail('ARITHMETIC', m.group(0), 'is', v)


def on(v, d=0, where=None):
    done['numbers'] += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d]|\.\d)', page if where is None else where): fail('NOT ON PAGE', s)


def fact(c, s):
    done['facts'] += 1
    if not c: fail('FACT', s)


near = lambda a, b, t=1e-9: abs(a - b) < t
W = lambda k: world[k]
fact(near(W('mood.log_evidence'), math.log(.5)) and near(W('mood.elbo_half'), N['bound']['0.5']) and near(W('mood.gap_half'), N['gap']['0.5']), 'the world agrees on one sat')
for k in ('0.5', '0.6', '0.9'): on(N['bound'][k], 3); on(N['gap'][k], 3)
fact(N['joint'] == [[3 / 16, 3 / 16, 1 / 8], [1 / 16, 1 / 16, 3 / 8]] and N['words'] == [.25, .25, .5], 'areas and evidence'); on(N['two_sats'][0], 4); fact(near(N['two_sats_posterior'], .9), '9 to 1')
R = N['rounds']; fact(near(R[0][1][0], 81 / 97) and near(R[0][1][2], 16 / 97), '81 to 16')
for r in (0, 1, 2, 3, 10): on(R[r][0], 3); on(R[r][1][0], 3); on(R[r][2][0][2], 3); on(R[r][2][1][2], 3)
for a, b in zip(W('mood.em'), R): fact(near(a[0], b[0], 1e-6) and near(a[1], b[1][0], 1e-6) and near(a[3], b[2][1][2], 1e-6), 'the world agrees on EM')
c = N['refit1']['counts'][1]; on(c[2], 2); on(c[0], 2); fact(near(sum(c), 16), '16 weighted words'); fact(all(near(m, .5) for r in R for m in r[3]), 'the prior stays 1/2')
fact(near(12 / 16, .75) and round((12 * R[10][1][0] + 4 * R[10][1][2]) / 16, 3) == .743, '0.743 is 0.75 with a little of the others'); fact(near(N['swapped'][0][0][2], R[10][2][1][2], 1e-5), 'names exchanged'); fact(N['stuck']['tables'][0] == N['stuck']['tables'][1], 'equal tables stay'); s2 = N['stuck']['cat_against_dog']; fact(all(near(v, .5) for r in s2[0] for v in r) and all(near(a, b) for a, b in zip(*s2[1])), 'cat against dog: every guess 1/2, then equal tables')
C = N['climb']; [on(C[i][1], 3) for i in range(6)]; [on(C[i][2], 3) for i in range(6)]; fact(all(b[1] >= a[1] - 1e-9 and b[2] >= a[2] - 1e-9 and b[1] <= b[2] + 1e-9 for a, b in zip(C, C[1:])), 'nothing ever falls'); on(C[2][1] - C[1][1], 3); on(C[2][2] - C[1][2], 3)
nl = lambda x, m, v: -.5 * math.log(2 * math.pi * v) - (x - m) ** 2 / (2 * v)
A = N['A']; q, p_ = A['q'], A['post']; w = W; fact(near(W('small_gaussian.log_evidence'), q['evidence']) and near(W('small_gaussian.elbo'), q['elbo']) and near(W('small_gaussian.gap'), q['gap']), 'the world agrees on the small Gaussian')
g_ = N['lesson']; [on(abs(v), 3) for v in (g_['rec'], g_['klp'], g_['elbo'], g_['gap'], q['evidence'], p_['rec'], p_['klp'])]; fact(near(p_['gap'], 0) and abs(A['mc'][0] - q['elbo']) < 3e-3 and abs(g_['mc'] - g_['elbo']) < 3e-3, 'no gap at the posterior; a million draws'); on(abs(q['elbo']), 3, adv)
s_ = N['strips']; on(s_['area'], 3); [on(v, 3) for k in ('prior', 'seen', 'product') for v in s_[k][3:4]]; [on(abs(nl(0, 0, v)), 3) for v in (1, .25)]; fact(near(s_['thin'], s_['closed'], 1e-8) and all(near(a[1], a[2], 1e-8) for a in N['sum_of_normals']), 'normal plus normal is normal')
for z in (.5,): [on(abs(v), 3) for v in (nl(z, 0, 1), nl(1.5, z, .25), nl(z, .9, .3), nl(1, 1, .3))]; on(nl(z, 0, 1) + nl(1.5, z, .25) - nl(z, .9, .3), 3)
on(abs(nl(0, 0, 1.25)), 3); fact(all(near(z - 4 * (1.5 - z), 5 * (z - 1.2)) for z in (-1, 0, 3)) and near(.5 * 1.2 ** 2 + 2 * .3 ** 2, .9), 'the slope of the bracket, and what is left of it'); fact(all(near(nl(z, 0, 1) + nl(1.5, z, .25) - nl(z, 1.2, .2), q['evidence']) for z in (-1, 0, 1, 2.7)), 'a perfect guess has no noise')
D = N['dip']; [on(v, 3) for v in D]; on(D[1] - D[0], 3); on(D[3] - D[2], 3); fact(D[2] > D[0] and D[3] < D[1], 'the bound rises and the evidence falls')
Z = N['split']; on(N['two_draws'], 3); [on(v, 3) for v in Z['0.9']]; [on(.5 * (v - 1 - math.log(v)), 3) for v in (.5, 2)]; on(Z['posterior'][0], 3); on(Z['posterior'][1], 3); fact(all(near(Z[k][0] - Z[k][1], N['bound'][b]) for k, b in (('prior', '0.5'), ('posterior', '0.75'), ('0.9', '0.9'))) and near(Z['prior'][1], 0), 'the split gives the same bound')
K = N['kl']; [on(K[k], 3) for k in ('dim1', 'dim2', 'total')]; fact(near(K['torch'], 1.75, 1e-6), 'torch agrees'); on(N['lean']['gap'], 3); fact(near(N['lean']['gap'], .5 * math.log(.36 / .36 ** 2)), 'the gap of the cloud that leans'); on(.5 * (.01 - 1 - math.log(.01)), 3)
for b in ('0.5', '1', '2'): on(N['beta'][b][0], 3)
fact(N['beta']['0.5'][0] > q['evidence'] > N['beta']['2'][0], 'below 1 no bound'); z = .9 - 1.3 * math.sqrt(.3); on(z, 3); on(-nl(1.5, z, .25), 3); on(-nl(1.5, z, .25) + g_['klp'], 3)
st = N['stories']['runs']; fact(all(5.3395 < r[0] < 5.3405 and .142 < r[1] < .1435 and r[3] == st[0][3] for r in st), 'five starts, one split, one in seven'); fact(near(1 / 7, st[0][1], .001), 'one in seven')
k_ = N['kinds']; on(k_['stories']); on(k_['present']); on(k_['small']); on(100 * k_['present_share'][0]); [on(v) for v in k_['words_per_story']]; [on(v, 1) for v in k_['marks_per_story']]; on(100 * k_['upon'][0], 1); on(100 * k_['upon'][1])
fact(k_['present_in_small'] > .99 * k_['present'] and k_['present_share'][0] < .5 and k_['verbs'] == [21, 21], 'nearly all present-tense stories are in the small kind, and they are not most of it')
list0 = st[0][3]; fact(all(x in list0 for x in ('says', 'sees', 'likes', 'does', 'has')), 'the words quoted from the list')
for k, d in (('1', 3), ('10', 3), ('100', 3), ('1000', 3)): on(N['iwae'][k][0], d, adv)
fact(all(near(N['iwae'][k][0], v, 4 * N['iwae'][k][1] + 6e-4) for k, v in (('1', -3.1689), ('10', -2.112), ('100', -1.952), ('1000', -1.933))), 'the importance-weighted bound, twice')
b_ = N['B']; on(b_['logpx'], 4, adv); on(b_['best_elbo'], 4, adv); on(b_['best_gap'], 3, adv); on(b_['mixture_gap'], 3, adv); [on(v, 4, adv) for v in N['cavi']['var_mu']]; on(N['cavi']['E_tau'][0], 4, adv); on(K['mc'][0], 3, adv)
fact(round(N['wobble']['start'][0], 2) == .16 and round(N['wobble']['end'][0], 2) == .08 and N['wobble']['end'][1] < 1e-9, 'the wobble of block 4')
fact(torch.__version__.startswith('2.15.0') and np.__version__ == '2.5.5', 'the versions named in Build it')
text = html.unescape(re.sub(r'<[^>]+>', '', raw)); space = {}
for i, c in enumerate(re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:], 1):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): exec(compile(c, 'build_it.py', 'exec'), space)
    if out.getvalue() != B[f'b{i}']['out']: fail('OUTPUT CHANGED', i)
    for part in (c.strip(), out.getvalue().strip()):
        if part not in text: fail('CODE OR OUTPUT NOT ON PAGE', i, part[:60])
print(done, 'problems', bad); sys.exit(1 if bad else 0)
