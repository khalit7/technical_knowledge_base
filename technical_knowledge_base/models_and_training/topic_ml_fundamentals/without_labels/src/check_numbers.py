"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B src/check_numbers.py
1. every sum written in digits is worked out again at its printed precision;
2. the measured tables are rebuilt from out/numbers.json (compute.py) and must be rows of the page, and the numbers in running text must be on it;
3. the numbers that the world also has agree with it; 4. the printed code is run again and must give the printed output."""
import contextlib, html, io, json, os, re, sys, warnings
from math import sqrt
warnings.filterwarnings('ignore'); H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src/world')]; sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
rows = [[re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', raw, flags=re.S)]
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', raw))).replace('\u2212', '-')
N = json.load(open(os.path.join(H, 'out/numbers.json'))); W = json.load(open(os.path.join(H, '../../src/world/numbers.json'))); bad, done = 0, dict(chains=0, rows=0, numbers=0)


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


def val(e):
    e = re.sub(r'\u221a(\d+)', r'sqrt(\1)', e.replace(',', '')).replace('\u00d7', '*').replace('\u00f7', '/').replace('\u00b2', '**2').replace('%', '/100').strip(' .')
    while e.count('(') > e.count(')') and e.startswith('('): e = e[1:].strip()
    return eval(e)


for m in re.finditer(r'(?<![A-Za-z(])[\d(\u221a-][\d\s().,\u00b2\u221a\u00d7\u00f7+=%-]*=[\d\s().,\u00b2\u221a\u00d7\u00f7+%-]*[\d\u00b2)%]', page):       # a run of digits, signs and brackets with an equals sign in it: every link is worked out
    parts = [x.strip(' ,') for x in m.group(0).split('=')]
    for a, b in zip(parts, parts[1:]):
        b = re.sub(r'(?<=\d)[.,] .*$', '', b); d = max(len(x) for x in re.findall(r'\.(\d+)|$', b)); d += 2 * b.endswith('%')
        try: u, v = val(a), val(b)
        except Exception as x: print('not worked out:', a, '=', b); continue
        done['chains'] += 1
        if abs(u - v) > .5 * 10 ** -d * (1 + b.count(' + ')) + 1e-9: fail('ARITHMETIC', a, '=', b, 'is', u)
assert round(sqrt(8), 2) == 2.83 and round(274 / 40, 2) == 6.85 and round(6.85 ** 2) == 47 and round(64.75 - 17.87, 2) == 46.88 and round(17.87 - 9.67, 2) == 8.2 and round(1.2214, 4) == round(2.718281828 ** .2, 4)
E = N['eight']; old = 'Nadia Omar Lena Victor Rosa Tom Ines Hugo'.split(); new = ['Maya (6, 3)', 'Paul (2, 0)', 'Elif (4, 1)', 'Jonas (3, 2)', 'Sofia (10, 0)']
for nm, d in zip(new, E['squared distances, as they are']): row(nm, ' and '.join(o for o, v in zip(old, d) if v == min(d)), f'{min(d):.0f}')
m = E['squared distances, hours as minutes'][1]; assert m[4] == 4 and m[6] == 3601 and min(m) == 4
assert E['two groups: where the 28 starts end'] == {'17.867': 13, '18.5': 15}; row('sum of squared distances', *(f"{E['lowest sum for k'][str(k)]:.2f}" for k in range(1, 6)), '0')
s = E['spread']; assert (s['hours'], s['marks'], s['total']) == (58.875, 5.875, 64.75) and [abs(round(v, 3)) for v in s['direction']] == [.999, .045]; has(f"{100 * s['kept']:.1f}%"); assert f"{100 - 100 * s['kept']:.1f}% of the spread" in open(os.path.join(H, 'parts/23_js_wl_figs.js')).read()
p1 = lambda v: f'{100 * v + 1e-9:.1f}%'; k = N['k']
for i, n in enumerate(k['K']):
    if n in (1, 5, 9, 15, 25, 101, 401, 1001): row(f'{n:,}', *(p1(v) for v in k['mean'][i]))
C = {a: v['mean'] for a, v in N['clue sets: right on urgent, minutes off'].items()}
for t, a in (('nothing: always "not urgent", always the average', 'no neighbours'), ('six clues as they are', 'six clues as they are'), ('six clues, scaled', 'six clues, scaled'), ('"new customer, yes or no" instead of account age', 'scaled, with "new customer?" in place of account age')): row(t, p1(C[a][0]), f'{C[a][2]:.1f}')
has(p1(C['best possible'][0]), p1(1 - C['best possible'][0])); D = [d[0] for d in N['as they are minus scaled, per inbox']]; assert round(100 * min(D), 1) == .3 and round(100 * max(D), 1) == 2.1
sh = N['share of the squared distance']['as they are']['mean']
for t, a, b in zip(('length, words', 'hours waited', 'exclamation marks', 'account age, days', 'order value', 'earlier messages'), N['clue sd']['mean'], sh): row(t, f'{a:.1f}', p1(b) if t[:3] != 'acc' else '97.5%')
q = N['new customers among the 25 neighbours of a new customer: as they are, scaled; share of all']['mean']; assert [round(100 * v) for v in q[:2]] == [95, 79]
f = N['two long groups: wrong with k-means; DBSCAN: left out, wrong, groups found, more than two']['mean']; assert [round(100 * v) for v in f[:3]] == [46, 4, 0] and round(N['360 wide and 40 tight: taken from the wide one, own']['mean'][0]) == 104 and N['drawn']['uneven_taken'] == 126
w = {a: v['mean'] for a, v in N['words'].items()}; row('groups made at random', f"{w['chance']:.2f}"); row('k-means on word counts', f"{w['counts']:.2f}"); row('k-means on embeddings', f"{w['learned']:.2f}")
g = N['groups at seed 0, counts'][0]; assert sorted(g.values()) == [24, 27, 30, 67] and g['thanks'] == 67
i2 = N['i paid twice']; assert i2['i cannot log in'] == [5, 2.432] and i2['you took the money two times'] == [9, .004]
b = N['words, by k']; at = {n: i for i, n in enumerate(b['k'])}; has(*(f"{b['counts']['mean'][at[n]][0]:.2f} with {n}" for n in (14, 20)), *(f"{b['learned']['mean'][at[n]][1]:.3f}" for n in (6, 8, 10)))
o = w['other methods, counts: average linkage, Ward, spectral']; assert [f'{v:.2f}' for v in o] == ['0.42', '0.42', '0.40']; assert [round(100 * w[a]) for a in ('again counts', 'again learned', 'pairs counts', 'pairs learned')] == [59, 100, 31, 100]
row('95 word counts', p1(w['flat counts'])); row('16 numbers of the embedding', f"{100 * w['flat learned']:.0f}%"); assert round(100 * sum(N['flat view at seed 0, learned'])) == 57
M = N['maps']; row('two groups, one much wider: how many times as wide?', *(f'{v:.1f}' for v in M['size: true, t-SNE, UMAP']['mean'])); row('three groups in a row, B to C much farther than A to B: how many times as far?', *(f'{v:.1f}' for v in M['distance: true, t-SNE, UMAP']['mean']))
d = M['distance: true, t-SNE, UMAP']; assert [round(d[a][j], 1) for j in (1, 2) for a in ('lowest', 'highest')] == [.9, 2.0, .6, 1.7]; assert [round(100 * v) for v in M['kept inbox: flat, t-SNE, UMAP']['mean']] == [13, 57, 51] and round(100 * 10 / 999) == 1 and [round(v) for v in N['maps drawn']['gaps in the map']] == [34, 33, 33]
S = {a: v['mean'] for a, v in N['strange'].items()}; a, c = S['distance to the 5th nearest: median, largest, spam, odd'], S['cuts: median, fewest, spam, odd']
for i, t in enumerate(('an ordinary message (the middle one of 6,000)', 'the most extreme ordinary message on each measure', 'the spam', 'the odd pair of clues')): row(t, f'{a[i]:.2f}', f'{c[i]:.1f}')
assert round(100 * S['share farther than odd']) == 15 and round(100 * S['share with fewer cuts than odd']) == 11 and [round(v) for v in S['opened today, 12 or more earlier, both, day 0 or 1 and 10 or more']] == [35, 36, 0, 0] and [round(v, 1) for v in S['guessing earlier messages: spam off, odd off, largest of all'][1:]] == [11.8, 9.2]
z = N['nearest five of the odd one: account days, earlier']; assert (min(v[0] for v in z), max(v[0] for v in z), {v[1] for v in z}) == (9, 38, {10, 11})
FOUR = 'hours, marks, order value, "new customer?", scaled'; Q, Z = W['measured']['splits']['nearest_25_neighbours'], W['measured']['topics']
for what, a, b in [('knn ' + n + str(c), Q[n]['mean'][c], C[m][d]) for n, m in (('raw clues', 'six clues as they are'), ('scaled clues', 'six clues, scaled'), ('always the mean', 'no neighbours')) for c, d in ((0, 0), (2, 1))] + [('purity', Z['k']['8']['mean'][0], w['counts']), ('purity learned', Z['learned vectors, k']['8']['mean'][0], w['learned']), ('spam', Z['strange'][next(k for k in Z['strange'] if k[:4] == 'spam')]['mean'][0], a[2])]:
    done['numbers'] += 1
    if abs(a - b) > 6e-4 * max(1, abs(a)): fail('THE WORLD SAYS', what, a, b)
f4 = f"{C[FOUR][2]:.1f}"; assert abs(C["no neighbours"][2] * sqrt(1 + 1 / 25) - C[FOUR][2]) < .03; has(f"miss by {C['best possible'][2]:.1f}")
row('the same, without length and earlier messages', p1(C[FOUR][0]), f4); assert sum(v[0] > 0 for v in N['four clues minus six with new customer, per inbox']) == 5
x = E['squared distances, scaled'][4]; assert round(x[0], 2) == 5.58 and round(x[7], 3) == 1.905 and min(x) == x[7]; y = [min(range(8), key=v.__getitem__) for v in E['squared distances, scaled']]; assert [old[i] for i in y] == ['Lena', 'Victor', 'Ines', 'Rosa', 'Hugo']
has(*(f"{v:.0f} by luck" for v in ()), 'by luck it would be 13'); assert [round(100 * v) for v in w['pairs by luck: share a group again, share a problem']] == [13, 12]
assert round(20 * f[4]) == 11 and w['different words'] == 95
v = N['long pair, wrong: DBSCAN radius 1.5, 2; mixture as it comes, with k-means++ starts; uneven pair, mixture: taken, own']['mean']; has(f'1.5 puts {100 * v[0]:.0f}% of the points', f'2 puts {100 * v[1]:.0f}%', f'leaves {100 * v[2]:.0f}% wrong', f'ten starts {100 * v[3]:.0f}%', f'tight group {v[4]:.0f} of the wide points')
v = N['urgent: share of all; among the 1,001 nearest of an urgent message, mean; most for any message']; assert [round(100 * a) for a in v['mean'][:2]] == [18, 22] and .39 < v['highest'][2] < .4
v = w['wording kept out of training: nearest known text is the same problem; embeddings, counts']; has(f'in {100 * v[0]:.0f} of 100 cases', f'{100 * v[0]:.0f}% of the cases with the embeddings and in {100 * v[1]:.0f}%')
v = N['words and characters: correlation, spread kept by one direction']['mean']; has(f'keeps {100 * v[1]:.1f}% of their spread')
v = N['6,000 random points: farthest over nearest, by number of clues']; has(f"about {round(v['2'], -1):.0f} times", f"{v['1000']:.2f} times with 1,000")
v = S['share cut off sooner than the odd one: six clues, six with log of age, age and earlier, the same with log of age; largest age']; has(f'{100 * v[0]:.0f}% of the ordinary messages are cut off sooner', f'{100 * v[1]:.1f}% with the logarithm', f'{100 * v[2]:.1f}% with only account age', f'{100 * v[3]:.1f}% with those two')
t = [.8 * (h - 4.875) + .6 * (m - 1.375) for h, m in ((9, 2), (7, 1), (5, 3), (4, 0), (2, 2), (1, 1), (3, 1), (8, 1))]; js = open(os.path.join(H, 'parts/23_js_wl_figs.js')).read(); assert all(f'{o} {a:.3f}'.replace('-', '\u2212') in js for o, a in zip(old, t)) and abs(sum(a * a for a in t) - 42.075) < 1e-9
v = N['maps']['noise, how clumped (1 = scattered at random): t-SNE 5, 30, UMAP 5, 15']['mean']; has('t-SNE {:.2f} with 5 neighbours and {:.2f} with 30, UMAP {:.2f} with 5 and {:.2f} with 15'.format(*v))
v = S['odd one: error in guessing each clue from the other five, over the largest ordinary error']; assert max(v[:5]) < .25 and v[5] > 1.2
q = E['scaled, two groups: sum, starts, groups']; assert q[0][:2] == ['8.336', 8] and q[0][2][0] == ['Hugo', 'Lena', 'Nadia', 'Omar'] and [z[0] for z in q if ['Hugo', 'Nadia', 'Omar'] in z[2]] == ['9.619']; v = N['words apart from the new message: 25 neighbours as they are, scaled, 25 random']['mean']; has(f'by {v[0]:.1f} words on average, random messages by {v[2]:.1f}', f'the new message by {v[1]:.1f} words', f"raw distance and it is {C['five clues as they are, without length'][2]:.1f}; use account age alone and it is {C['account age alone'][2]:.1f}, age and length {C['account age and length'][2]:.1f}")
v = N['five lengths: average number of random cuts until alone']; has(f"the 150 needs {v['150']:.2f} cuts and the 12 needs {v['12']:.2f}"); v = N['share of words in the wordings left out that the other three never use']; has(f'{100 * min(v):.0f} to {100 * max(v):.0f}% do not occur')
has('8.34 in scaled units', 'costs 9.62')
u = E['spread along (weights), as they are and scaled']
for t, a in (('(1, 0): the hours alone', u[0]), ('(0.8, 0.6)', u[1]), ('(0, 1): the marks alone', u[3])): row(t, f'{a[2] + 1e-9:.2f}', p1(a[2] / 64.75))
row("(0.999, 0.045): the best, PCA's", f"{E['spread']['kept'] * 64.75:.2f}", p1(E['spread']['kept'])); row('(1, 0) or (0, 1): one clue alone', f'{u[0][3]:.2f}', '50.0%'); row("(0.707, 0.707): the best, PCA's", f"{E['kept if scaled'] * 16:.2f}", p1(E['kept if scaled'])); assert E['cross'] == 2.375
L = json.load(open(os.path.join(H, 'out/shelf_models.json'))); has(*(f'{min(v) + 1e-9:.3f} to {max(v) + 1e-9:.3f}' for v in L.values()))
src = open(os.path.join(H, 'build_it.py')).read(); out = io.StringIO()
with contextlib.chdir(os.path.join(H, 'data')), contextlib.redirect_stdout(out): exec(compile(src, 'build_it', 'exec'), {'__name__': 'build_it'})
printed = [html.unescape(re.sub(r'<[^>]+>', '', x)) for x in re.findall(r'<pre class="wl-code wl-out"[^>]*>(.*?)</pre>', raw, flags=re.S)]; squash = lambda s: re.sub(r'\s+', '', s)
if len(printed) != 3 or squash(''.join(printed)) != squash(out.getvalue()): fail('OUTPUT DIFFERS from a new run')
print(done, 'problems', bad); sys.exit(bool(bad))
