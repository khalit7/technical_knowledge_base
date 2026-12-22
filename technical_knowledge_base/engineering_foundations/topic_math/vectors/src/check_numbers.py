"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. arithmetic of the prose, redone from the numbers printed in it, at the printed precision;
2. every number taken from out/numbers.json, formatted, must be on the page;
3. the printed code and output are build_it.py and its real output (rerun here)."""
import html, json, math, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div)\b)', ' <', raw)))).replace('−', '-').replace(',', '')
N = json.load(open(os.path.join(H, 'out/numbers.json')))
bad = done = 0


def on_page(v, d):
    global bad, done
    done += 1; s = f'{v:.{d}f}'
    if not re.search(r'(?<![\d.])' + re.escape(s) + r'(?!\d)', page):
        bad += 1; print('NOT ON PAGE', s)


r5 = math.sqrt(5); e2 = [math.exp(v) for v in (4, 2, 0)]
for v, printed, d in [(r5, 2.236, 3), (math.sqrt(2), 1.414, 3), (2 / 2.236, .894, 3), (1 / 2.236, .447, 3), (8 / 9, .889, 3), (math.hypot(.5, .5), .707, 3), (1.3133 - .0156, 1.2977, 4), (.7980 - .6095, .1885, 4),
                      (1.2977 / (1.049 * 1.496), .827, 3), (.1885 / (1.049 * 2.351), .076, 3), (1.049 * 3.072 * .3529, 1.137, 3), (3 / 2, 1.5, 1), (1.5 * math.sqrt(2), 2.121, 3), (3 / math.sqrt(2), 2.121, 3), (math.hypot(1.2, 1.6) * 5, 10, 0), (2 / math.sqrt(32), .354, 3), (2 / math.sqrt(768), .072, 3), (2 / math.sqrt(1024), .0625, 4),
                      (math.degrees(math.acos(2 / r5)), 26.6, 1), (math.cos(math.pi / 4), .707, 3), *((v / sum(e2), p, 3) for v, p in zip(e2, (.867, .117, .016)))]:
    if abs(round(v, d) - printed) > 1e-9:
        bad += 1; print('ARITHMETIC', v, 'printed', printed)
    on_page(printed, d)
Q = N['swap_same_length']; P, L, S, X, R, G, A = (N[k] for k in ('pairs', 'lengths', 'swap', 'next_word', 'random', 'gpt2', 'all_pairs'))
top = lambda w: dict(X[w]['top'])
for v, d in [*((P[k]['dot'], 4) for k in ('cat dog', 'cat sat')), *((P[k]['degrees'], 1) for k in ('cat dog', 'cat sat')), *((P[k]['cosine'], 3) for k in ('cat dog', 'big small', 'hot cold', 'good bad', 'cat cats', 'cat hey')), *((L[w], 3) for w in ('cat', 'dog', 'sat', 'hey')),
             *((v, 3) for _, v in N['cat_by_dot'] + N['cat_by_cosine'][1:]), *((S[w], 3) for w in ('cat', 'dog', 'sat')), *((Q[w], 3) for w in ('dog', 'sat', 'cats', 'hey')), (Q['dog'] - S['cat'], 3), (Q['sat'] - S['cat'], 3), (N['cat_dog_before_training'], 3), *((v, 3) for s in N['by_seed'].values() for v in s.values()), (A['average_cosine'], 3),
             *((top('cat')[w] * 100, 1) for w in ('.', 'was', 'named')), *((top('dog')[w] * 100, 1) for w in ('.', 'was', 'named')), *((top('sat')[w] * 100, 1) for w in ('down', 'on')),
             *((X['overlap'][k] * 100, 0) for k in ('cat dog', 'cat sat', 'big small')), *((R[k]['largest'], 3) for k in ('32', '768')), (R['32']['share_within_limit'] * 100, 1), (G['emb_rand_cos_mean'], 3), (G['emb_mean_norm_over_avg_norm'], 3),
             (N['length_range']['shortest'][1], 3), (N['length_range']['longest'][1], 3), (A['share_above_0.8'] * 100, 2)]:
    on_page(v, d)
pick = [i for i, w in enumerate(G['emb_words']) if w.strip() in ('cat', 'dog', 'sat', 'king', 'queen', 'Paris', 'London')]
for i in pick:
    for j in pick:
        if i != j: on_page(G['emb_cos'][i][j], 3)
assert (P['cat dog']['products_above_zero'], P['cat sat']['products_above_zero'], S['predictions'], A['pairs']) == (29, 20, 952, 1999000) and '952 predictions' in page
assert round(X['overlap']['cat cats'], 2) == round(X['overlap']['big small'], 2) and R['768']['share_beyond_0.3'] == 0
sys.path.insert(0, os.path.join(H, '../../src/world')); import prepare  # noqa: E402
assert [len(set(prepare.load()[k][2].tolist())) for k in ('train', 'held')] == [19791, 2199] and '19791 stories' in page and '2199 stories held out' in page
assert json.load(open(os.path.join(H, '../../src/world/runs/grown_seed0.json')))['parameters'] == 336384 and '336384 weights' in page
assert 'The list for cat starts ' + ' '.join(f'{v:.3f}' for v in N['cat_first_three']) + '.' in page
B = N['swap_all_words']; assert B['words'] == 1999
for k in ('0.6 to 1', '0.2 to 0.4'):
    assert f"{B['bands'][k]['smallest']:.2f} to {B['bands'][k]['largest']:.2f}" in page, k
for d, t in ((4, 2), (100, 10), (10000, 100)):   # root mean square of a total of d tosses, from the exact distribution
    lg = [math.lgamma(d + 1) - math.lgamma(k + 1) - math.lgamma(d - k + 1) - d * math.log(2) for k in range(d + 1)]
    assert abs(math.sqrt(sum(math.exp(p) * (2 * k - d) ** 2 for k, p in enumerate(lg))) - t) < 1e-6 and f'{t / d:g}' in page
assert .65 < sum(math.comb(100, k) for k in range(101) if abs(2 * k - 100) <= 10) / 2 ** 100 < .75 and 'With 100 tosses, about seven totals in ten are no larger' in page   # 0.729
R5 = [B['bands'][k]['average_rise'] for k in ('0.6 to 1', '0.4 to 0.6', '0.2 to 0.4', '0 to 0.2', '-1 to 0')]
assert '%.2f above 0.6 then %.2f %.2f and %.2f for each step of 0.2 down and %.2f below 0' % tuple(R5) in page
code = re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:]
out = subprocess.run([sys.executable, '-B', os.path.join(H, 'build_it.py')], capture_output=True, text=True, check=True).stdout
assert out == open(os.path.join(H, 'out/build_it.txt')).read(), 'the saved output is not the real one'
txt = html.unescape(re.sub(r'<[^>]+>', '', raw))
for c in code:
    assert c.strip() in txt, 'code differs from the page'
for line in out.strip().split('\n'):
    assert line in txt, 'output differs from the page: ' + line
print(f'{done} numbers checked, problems {bad}; code and output match'); sys.exit(1 if bad else 0)
