"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B src/check_numbers.py
1. every sum written in digits is worked out again at its printed precision;
2. the tables are rebuilt from out/numbers.json (written by compute.py) and must be rows of the page;
3. the numbers in running text must be on the page as out/numbers.json rounds them;
4. the printed code is run again and must give the printed output."""
import contextlib, html, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src/world')]; sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
rows = [[html.unescape(re.sub(r'<[^>]+>', '', c)).replace('\xa0', ' ').strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', raw, flags=re.S)]
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', raw))).replace('\u2212', '-')
D = json.loads(re.search(r'\{.*\}', open(os.path.join(H, 'parts/22_js_tb_data.js')).read(), flags=re.S).group(0)); N = open(os.path.join(H, 'out/numbers.json')).read(); N = json.loads(N); B = json.load(open(os.path.join(H, 'out/blocks.json')))
bad, done = 0, dict(chains=0, rows=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


def row(*cells):
    done['rows'] += 1
    if not any(r[:len(cells)] == list(cells) for r in rows): fail('NO SUCH ROW', cells)


def has(*ss):
    for s in ss:
        done['numbers'] += 1
        if s not in page: fail('NOT ON PAGE', s)


num = r'\(?-?\d+(?:\.\d+)?\)?'
for m in re.finditer(rf'(\u221a?\(*{num}(?: [\u00d7\u00f7+-] {num})+\)*(?: [\u00d7\u00f7+-] {num})*\)?) = (-?\d+(?:\.\d+)?)', page.replace('10,000', '10000')):
    e = m.group(1).replace('\u00d7', '*').replace('\u00f7', '/').replace('\u221a', 'sqrt')
    if e.count('(') != e.count(')'): continue
    if page[m.start() - 1] == '/' or page[m.end():m.end() + 1] == '/' or re.search(r'ln ?$', page[:m.start()][-4:]): continue   # fractions such as 4/8 are checked below; a logarithm is not a sum
    from math import sqrt
    v = eval(e); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
    if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', m.group(0), 'is', v)
# hand sums with several terms, and products inside sums
from fractions import Fraction as Fr
for t in ('3/8 × 5/8 = 15/64', '2 × 3/4 × 1/4 = 6/16 = 3/8', '4/8 × 3/8 + 4/8 × 0 = 3/16', '15/32 − 6/32 = 9/32', '2 × 3/5 × 2/5 = 12/25', '5/8 × 12/25 + 3/8 × 0 = 60/200 = 3/10', '2/4 × 0 + 2/4 × 1/2 = 1/4'):
    has(t.replace('−', '-')); v = [eval(re.sub(r'(\d+)/(\d+)', r'Fr(\1,\2)', x).replace('×', '*').replace('−', '-')) for x in t.split(' = ')]
    if len(set(v)) != 1: fail('FRACTIONS', t, v)
F_ = lambda v: f'{v:.3f}'; pc = lambda v, d=1: f'{v * 100 + 1e-9:.{d}f}%'
W = json.load(open(os.path.join(H, '../../src/world/numbers.json')))
Q = {d['q']: d for d in N['first question']}; row_q = {'5 hours or more?': 'hours 5', '4 hours or more?': 'hours 4', '9 hours or more? (3 marks or more? the same counts)': 'hours 9', '7 hours or more? (2 marks or more? the same counts)': 'hours 7', '3 hours or more?': 'hours 3', '2 hours or more? (1 mark or more? the same counts)': 'hours 2', '8 hours or more?': 'hours 8'}
for name, k in row_q.items(): d = Q[k]; row(name, f"{d['yes'][1]} of {d['yes'][0]}", f"{d['no'][1]} of {d['no'][0]}", f"{d['after']} = {F_(d['after_'] + 1e-9)}")
for a, b in (('hours 9', 'marks 3'), ('hours 7', 'marks 2'), ('hours 2', 'marks 1')): assert Q[a]['yes'] == Q[b]['yes'] and Q[a]['no'] == Q[b]['no']
assert Q['hours 2']['mistakes'] == 3 and Q['hours 5']['gain'] == '9/32'
T = N['one tree']; assert re.sub(r'\s', '', open(os.path.join(H, 'parts/23_js_tb_figs.js')).read()).count(','.join(f'[{k},{v * 100:.1f}]' for k, v in zip(T['questions in a row'][:-1], T['right']['mean']))) == 1
for k, a, b in zip(T['questions in a row'], T['right']['mean'], T['wrong though certain']['mean']): row(str(k), pc(a), pc(b))
f = N['first questions, three-question trees']; assert sum(c == 'account_days' for c, _ in f) == 4 and (lambda h: (f'{min(h):.1f}', f'{max(h):.1f}') == re.search(r'between ([\d.]+) and ([\d.]+) hours, and account age second', page).groups())([v for c, v in f if c == 'hours']) and all(any(abs(v - 29.5) < .01 for v in a) for a in N['account age questions'])
D2 = N['two inboxes of 400']; row('at most 3 questions in a row', pc(D2['three questions']['disagree']), pc(D2['three questions']['mistakes'])); row('no limit', pc(D2['no limit']['disagree']), pc(D2['no limit']['mistakes'])); has(pc(D2['forest of 300']['disagree']), pc(D2['forest of 300']['mistakes']))
R = N['forest']
for i, k in enumerate(R['trees']): row(str(k), pc(R['all six clues']['mean'][i]), pc(R['two clues per question']['mean'][i]))
assert R['seeds where two clues win at 300'] == 8; assert [pc(v) for v in R['left-out and held-out accuracy']['mean']] == ['89.7%'] * 2
O = N['one message']; assert [int(v) for v in O['first ten trees']] == [1, 1, 1, 1, 1, 1, 0, 1, 1, 0] and O['share of trees saying 0 or 1 exactly'] == 1; has('0.753', '0.715'); assert round(O['p'], 3) == .715 and round(O['average of the first k']['300'], 3) == .753
assert [round(v, 3) for v in (N['missed']['of 8'], N['missed']['of them'])] == [.344, .368]
a, b = N['two rounds']; assert a['guesses after'] == [23, 23, 57, 57] and b['guesses after'] == [22, 22, 56, 60]
for t in ('10', '20', '30'): row(f'more than {t} words?', *(f'{x["questions: left mean, right mean, squared error left"][t][2]:.1f}'.removesuffix('.0') for x in (a, b)))
E8 = N['round on the eight']; has(*(F_(v) for v in (E8['start score'], *E8['q yes, no'], *E8['loss before, after'])))
for k in ('0.3', '0.1', '0.05', '0.02'): r = N['rounds'][k]; row(k, str(r['best rounds']), F_(r['loss there']), F_(r['loss after 1000']))
r = N['rounds']['1.0']; row('1', '2', F_(r['loss there']), 'above 4'); assert r['loss after 1000'] > 4 and pc(N['rounds']['0.05']['right there']) == '90.0%'
e = N['the eight inboxes']; has(*(F_(v) for v in (e['best possible, on these labels']['mean'][1], e['always the share']['mean'][1])), pc(e['best possible, on these labels']['mean'][0]), pc(e['always the share']['mean'][0]))
S = N['search']; g = S['grid, random: average of the best trial']; h = S['grid, random: share within 0.003 of the best']; row('grid, 3 × 3', f'{g[0]:.4f}', pc(h[0], 0)); row('random', f'{g[1]:.4f}', pc(h[1], 0)); two = lambda v: [f'{x:.2f}' for x in v]; has('from 0.237 to 0.410', 'from 0.28 to 1.43', 'moves the loss by 0.018', 'by up to 0.017', 'that close in 99%', 'of the map is 0.237'); assert [F_(v) for v in S['over all steps, price 1']] == ['0.237', '0.410'] and two(S['step 1, over the prices']) == ['0.28', '1.43'] and F_(S['steps 0.02 to 0.3: range over the steps at price 1'][2]) == '0.018' and F_(S['steps 0.02 to 0.3: largest range over the prices']) == '0.017' and f"{S['random, share within 0.003, by number of trials']['20'] * 100:.0f}" == '99' and F_(S['best']) == '0.237'
M = N['trees that ask about marks']; has('15 of their 16 questions about marks'); assert M['3']['trees that ask'] == 1 and M['4']['trees that ask'] == M['4']['trees that ask among new'] == M['5']['trees that ask'] == 8 and M['4']['questions about marks among new, regular, both'] == [15, 1, 0] and M['5']['questions about marks among new, regular, both'] == [36, 2, 1]
assert N['depth, inbox by inbox: 5 beats 4, 5 beats 6, best depth'][:2] == [6, 7]; has(pc(N['smallest leaf, no other limit']['right']['mean'][3]))
G = [d['after'] for d in N['second question']]; assert [d['q'] for d in N['second question']][:2] == ['hours 8', 'marks 2'] and G == ['1/4', '1/4', '1/3', '1/3', '1/3']
v = O['average of 300 trees, each of the eight inboxes']; has(f'say {min(v):.2f} to {max(v):.2f} for this message, {sum(v) / 8:.3f} on average')
v = N['squared error, rounds 1 to 8']; has(f'{v[2]:.1f} after the third, {v[3]:.1f}, {v[4]:.1f}, {v[5]:.1f} after the sixth')
v = N['changed answers, unlimited tree on inbox 0']; has(f"{v['log(1 + x), held out'] * 100:.1f}% on one inbox"); assert v['log(1 + x), training'] == v['x * 8, held out'] == 0
sg = lambda z: 1 / (1 + 2.718281828459045 ** -z); has('from 0.375 to 0.3987, up by 0.0237'); assert f'{sg(-.411):.4f}' == '0.3987' and f'{sg(-.411) - sg(-.511):.4f}' == '0.0237'
x = N['arena']['medium']; has('the trees have 398 points less'); assert x['best that is no tree'][2] - x['best trees'][2] == 398
assert N['rounds']['0.05']['within 0.002 of it'] == [86, 228] and abs(34 / 3 - 11.3) < .05 and abs(1700 / 101 - 16.8) < .05; has('between 86 and 228 rounds')
K = N['network']; nm = ['network, six clues', 'network, six clues and a yes-or-no clue "new customer"', 'boosted trees, six clues']
for i, k in enumerate(nm): row(k, pc(K['right']['mean'][i]), F_(K['loss']['mean'][i]))
assert K['seeds where the told network has the lower loss than the trees'] == 7
C = N['cliff']; has(*(f'from {m[9]:.2f} to {m[10]:.2f}' for m in [C['the rule'], C['network, trees, line'][1], C['network, trees, line'][0]]))
AR = N['arena']
for k, t in (('tiny', 'up to 1,000'), ('small', '1,001 to 10,000'), ('medium', '10,001 to 100,000'), ('large', '100,001 to 1,000,000')):
    x = AR[k]; two_ = [z for z in rows if z and z[0] == t]; assert len(two_) == 2, two_; rr, ra = two_; g_ = x['error gap in percent: best trees, Kumo-Tabular, smallest of all']; o_, t_ = x['best that is no tree'], x['best trees']
    assert rr[1:3] == [f'{g_[0][2]:.0f}%', f'{g_[2][2]:.0f}%'] and rr[3].startswith(g_[2][0].split(' (')[0]) and g_[2][0] == o_[0], (rr, g_)
    assert ra[1:] == [f"{o_[0].split(' (')[0]}, {o_[2]:.0f}", f"{t_[0].split(' (')[0]}, {t_[2]:.0f}", f'{o_[2] - t_[2]:.0f}', f"{x['expected share of wins of the trees'] * 100:.0f} of 100"], (ra, x)
assert [f"{AR[k]['error gap in percent: best trees, Kumo-Tabular, smallest of all'][1][2]:.0f}" for k in ('tiny', 'small', 'medium', 'large')] == ['10', '10', '5', '7']  # the figure
g_ = AR['small']; assert g_['error gap in percent: best trees, Kumo-Tabular, smallest of all'][0][0].startswith('LightGBM') and f"{g_['improvability in percent: first place, best trees'][1][2]:.0f}" == '25'; has('LightGBM with 23%; CatBoost')
assert f"{sg(-.510826 + 1.6):.3f}" == '0.748' and f"{sg(-.510826 - 1.6):.3f}" == '0.108'; import csv as _c
_r = {re.sub(r'\]\(.*?\)', '', q['Model']).strip('['): q for q in _c.DictReader(open(os.path.join(H, 'inputs/tabarena/ba_medium.csv'), encoding='utf-8'))}; _p = next(k for k in next(iter(_r.values())) if k.startswith('Median Predict'))
_i = next(k for k in next(iter(_r.values())) if k.startswith('Improvability')); has(f"has a gap of {float(_r['CatBoost (default)'][_i]):.1f}% (tuned: {float(_r['CatBoost (tuned + ensembled)'][_i]):.1f}%)", 'first three rows (10%, 10%, 5%)')
assert f"{float(_r['CatBoost (default)'][_p]):.2f}" == '0.04' and f"{float(_r['Causilo 1.5 (default)'][_p]):.1f}" == '0.7'
x = AR['TabArena']; has(f"{x['best trees'][0]}th with {x['best trees'][3]:.0f}", f"{x['best network'][0]}th with {x['best network'][3]:.0f}", f"{x['first'][2]:.0f} for the leader", f"{x['entries']} entries")
I = N['importance']; 
for j, t in ((3, 'account age'), (1, 'hours waited'), (2, 'exclamation marks'), (4, 'order value'), (5, 'earlier messages'), (0, 'length in words')): row(t, F_(I['loss rises when shuffled']['mean'][j]).replace('-', '\u2212'), f"{I['the forest' + chr(39) + 's own number']['mean'][j]:.2f}")
assert I['forest puts length above marks, seeds'] == 8
for t, v in zip(('hours, without a twin in the table', 'hours, with the twin there', 'the twin', 'both together (both columns get the same shuffle)'), N['twin']['mean']): row(t, F_(v))
assert abs(N['twin']['mean'][4] - N['twin']['mean'][5]) < .002
m_ = json.dumps(W['measured']); has('83.8%', '0.415', '0.224', '0.248')
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); src = open(os.path.join(H, 'build_it.py')).read(); out = io.StringIO()
with contextlib.redirect_stdout(out): exec(compile(src, 'build_it', 'exec'), {'__name__': 'build_it'})
printed = [html.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<pre class="tb-code tb-out"[^>]*>(.*?)</pre>', raw, flags=re.S)]
squash = lambda s: re.sub(r'\s+', '', s)
if len(printed) != 4 or squash(''.join(printed)) != squash(out.getvalue()): fail('OUTPUT DIFFERS from a new run')
print(done, 'problems', bad); sys.exit(bool(bad))
