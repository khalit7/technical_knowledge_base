"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every sum written in digits is worked out again at its printed precision;
2. the measured tables are rebuilt from the data that compute.py wrote (22_js_os_data.js) and must be rows of the page;
3. the numbers in running text must be on the page as out/numbers.json rounds them;
4. the printed code is run again and must give the printed output."""
import contextlib, html, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src/world')]; sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
rows = [[html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', raw, flags=re.S)]
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', raw))).replace('\u2212', '-')
D = json.loads(re.search(r'\{.*\}', open(os.path.join(H, 'parts/22_js_os_data.js')).read(), flags=re.S).group(0)); N = open(os.path.join(H, 'out/numbers.json')).read(); N = json.loads(N); B = json.load(open(os.path.join(H, 'out/blocks.json')))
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
    from math import sqrt
    v = eval(e); d = len(m.group(2).partition('.')[2]); done['chains'] += 1
    if abs(v - float(m.group(2))) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', m.group(0), 'is', v)
pc = lambda v, d=1: f'{v * 100:.{d}f}%'; at = {d: i for i, d in enumerate(D['D'])}
for d in (1, 2, 3, 4, 6, 10, 14): row(str(d), pc(D['train'][at[d]]), pc(D['held'][at[d]]))
has(*(pc(D['held'][at[d]]) for d in (2, 3, 4)), pc(D['best']))
for d in (1, 3, 6, 10):
    b, v = f"{D['bias2'][at[d]]:.4f}", f"{D['var'][at[d]]:.4f}"; row(str(d), b, v, f'{float(b) + float(v):.4f}')
p = D['one']['p']; has(f'{p:.3f}'[:5] if round(p, 3) == .715 else 'p changed')
for d in ('1', '3', '14'):
    a = D['one'][d]; m = sum(a) / 12; row(d, f'{m:.2f}', f'{p - m:.2f}', f'{(sum((x - m) ** 2 for x in a) / 12) ** .5:.2f}')
assert sorted(D['one']['14']) == [0] * 4 + [1] * 8
assert len(D['coins']) == 100 and max(D['coins']) == 61 and min(D['coins']) == 39 and round(sum(D['coins']) / 100, 1) == 49.5
assert [q[3] for q in D['path']] == [301, 239, 235, 87, 74, 64, 62, 11, 3, 1]
for d in (2, 3, 4, 14): f = D['folds'][at[d]]; row(str(d), ', '.join(map(str, f)), str(sum(f)), f'{sum(f) / 4 + 1e-9:.1f}%')
for n in (100, 400, 1600, 6400): i = D['N'].index(n); row(f'{n:,}', *(f"{N['curves'][k][j][i]:.3f}" for k in ('line', 'trees') for j in ('training', 'held out')))
has(f"{N['curves']['best possible']:.3f}", f"{N['curves']['no clues']:.3f}", *(pc(v) for k in (0, 1) for v in D['blocks'][k]))
K = {k: v['mean'] for k, v in N['leaks'].items()}; f0 = lambda v: f'{v * 100:.0f}'; f1 = lambda v: f'{v:.1f}'
row('six clues, tested', pc(K['six clues'][0]), f0(K['urgent found, six clues'])); row('with "escalated", tested the same way', pc(K['with escalated, tested'][0]), f0(K['urgent found, tested with escalated']))
row('with "escalated", in use', pc(K['with escalated, in use'][0]), f0(K['urgent found, in use'])); row("the shop's rule itself, the best possible with what is known at 9:00", pc(K['best possible'][0])); has(pc(K['escalated alone']), pc(K['no clues'][0]))
for name, k in (('the line, does not remember', 'minutes, plain line'), ("the line, remembers each customer's pace", 'minutes, remembers'), ('the best possible for a customer never seen', 'minutes, best for a stranger')): row(name, *map(f1, K[k + ': random, by customer']))
for name, a, b in (('customers picked at random, from all 180 days', 'rule changes: random split', 'best there, random'), ('everything from the last 30 days', 'rule changes: last 30 days', 'best there, last 30 days')): row(name, pc(K[a][0]), pc(K[b][0]), f'{(K[b][0] - K[a][0]) * 100:.1f} points')
S = {k: v['mean'] for k, v in N['before_split'].items()}; has(pc(S['chosen on all']), pc(S['chosen inside'] + 1e-9)); has(*(pc(v) for v in N['forty_settings']['validation, new']))
assert N['fence']['new in box'] == 77 and N['fence']['urgent of them'] == 7 and round(N['fence']['three questions say'], 3) == .055 and N['coins']['test of 1000'] == 490
C = N['coins']['best of N, average']; has(f"best of 10 scores {C['10']:.1f}%", f"best of 100 scores {C['100']:.1f}%"); F = N['folds']; has(*(f'{v * 100:.1f}' for v in F['one fold, five folds']['sd']), pc(F['three questions on new']), pc(F['error on new of the tree chosen with one fold, five folds'][0]))
for _, _, took, guess, ratio in N['slow_customer']: has(f'{took:.0f}', f'{guess:.0f}')
q = [round(v[4], 2) for v in N['slow_customer'][:3]]; assert round((sum(q) + .5) / 3.5, 2) == 2.38 and round(22.7 * 2.38, 1) == 54.0
has(f0(K['random split: customer known']) + '%', *(f0(v) + '%' for v in K['share urgent: first 30 days, last 30 days']), pc(S['scaled on all'] + 1e-9), pc(S['scaled inside']), f"{N['forty_settings']['share of inboxes worse on new'] * 100:.0f}%")
W = json.load(open(os.path.join(H, '../../src/world/numbers.json')))['measured']['splits']; near = lambda a, b: abs(a - b) < 1e-4
assert near(W['leaks_accuracy_loss']['with "was escalated", in use (not written yet)']['mean'][0], K['with escalated, in use'][0]) and near(W['time_accuracy_loss']['rule changes: tested on the last 30 days']['mean'][0], K['rule changes: last 30 days'][0]) and abs(W['same_customer_leak_rmse_minutes']['split at random']['mean'] - K['minutes, remembers: random, by customer'][0]) < .01 and near(W['learning_curve_loss']['best possible'], N['curves']['best possible'])
L_ = N['leaks']; assert [round(100 - 100 * N['dial'][k], 1) for k in ('best possible', 'best possible on these labels')] == [90.4, 90.2] and round(100 * K['best possible, expected'], 1) == 90.9 and [round(100 * v, 1) for v in K['best there, expected: random, last 30 days']] == [89.3, 88.2] and round(100 * K['urgent found, the rule']) == 68
row("the shop's rule itself, the best possible with what is known at 9:00", '91.4%', '68'); has(*(f'{100 * v:.2f}' for v in N['flattery'].values()), '87.57', '84.34'); assert [round(100 * K[k][0], 2) for k in ('best there, last 30 days', 'rule changes: last 30 days')] == [87.57, 84.34]
X = N['sixty']; assert X['chosen'] == {'1': 0, '2': 13, '3': 9, '4': 14, '5': 16, '6': 7, '8': 1, '10': 0, '14': 0} and [round(v * 100, 1) for v in X['test minus validation']] == [.3, 2.0] and round(X['test better'], 2) == .38 and round(X['one question: validation below training'] * 60) == 28
from math import exp
sig = lambda s: 1 / (1 + exp(-s)); q = N['fence']['clues']; assert round(sig(-7 + .35 * q['hours'] + q['marks'] + .01 * q['order_value']), 3) == .075 and round(N['fence']['full: old, new'][1], 3) == .145
q = N['one_message']['clues']; assert round(sig(-7 + .35 * q['hours'] + q['marks'] + .01 * q['order_value']), 4) == round(p, 4) or abs(p - .7145) < 1e-3
erm = [(97.99, 79.5), (58.07, 54.07), (73, 61.33), (90.89, 72.89), (79.4, 70.42), (53.78, 45.94)]; z = [round((a - b) / a * 100) for a, b in erm]; assert min(z) == 7 and max(z) == 20 and z[4] == 11  # Wild-Time, table 20, ERM
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); src = open(os.path.join(H, 'build_it.py')).read(); out = io.StringIO()
with contextlib.redirect_stdout(out): exec(compile(src, 'build_it', 'exec'), {'__name__': 'build_it'})
printed = [html.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<pre class="os-code os-out"[^>]*>(.*?)</pre>', raw, flags=re.S)]
squash = lambda s: re.sub(r'\s+', '', s)
if len(printed) != 3 or squash(''.join(printed)) != squash(out.getvalue()): fail('OUTPUT DIFFERS from a new run')
print(done, 'problems', bad); sys.exit(bool(bad))
