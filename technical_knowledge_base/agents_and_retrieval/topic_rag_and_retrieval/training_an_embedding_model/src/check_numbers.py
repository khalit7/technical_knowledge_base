"""Compare the page's numbers with the recorded runs (runs/*.json). Usage, from anywhere: python3 -B check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f'{H}/runs/{n}.json'))
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(f'{H}/../index.html').read(), flags=re.S)
s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-'); s = re.sub(r' ([,.:;)])', r'\1', s)
bad = n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if p not in s: bad += 1; print('NOT ON PAGE:', p)
f = lambda x, d=3: f'{x + 1e-9:.{d}f}'; st, pr, ex, r, prep, ch, cf = (L(x) for x in ('step', 'pairs', 'extras', 'results', 'prep', 'choose', 'choose_food')); m, p = r['means'], r['paired']
def rg(a, k, sign='+'): x = p[a][k]; return f"{x['diff']:{sign}.3f} ({x['low']:.3f} to {x['high']:.3f})"
nd = lambda a, g='300': f(m[a][g]['ndcg@10']); top = lambda a: round(m[a]['first three of the 188, claims'])
# opening, section 1
has(f"For {top('before')} of 188 test claims", f"does it for {top('bm25 itself')}", f"{top('unpaired before')} of the 188 claims, MiniLM for {top('before')}")
for k, lab in (('obesity / body-mass index', '"body-mass index"'), ('obesity / prison', '"prison"'), ('obesity / river', '"river"')): has(f'"obesity" and {lab} {f(pr["before pairs"]["words"][k])} {f(pr["after pairs"]["words"][k])}')
b, a = ([v for _, v in pr[k]['claims']['obesity']] for k in ('before pairs', 'after pairs')); has(f'between {f(min(b))} and {f(max(b))}', f'from {f(min(a))} to {f(max(a))}')
# sections 2 to 4
B, A = st['before'], st['after']; t = B['table']; row = t[3]
has(f'{f(row[1])}, and the right abstract second, {f(row[3])}', f'clash in {10 * ex["share of random batches with a clash"]["32"]:.0f} of 10 cases')
import math
w = [math.exp(v / .05) for v in row]; sh = [x / sum(w) for x in w]
for nme, v, x, q in zip(('kidney', 'drugs', 'alcohol', 'desmond, the right one'), row, w, sh): has(f'{nme} {v:.4f} {v / .05:.3f} {x:,.0f} {q:.0%}')
has(f'= {f(-math.log(sh[3]))}', f"four rows: {f(sum(-math.log(math.exp(t[i][i] / .05) / sum(math.exp(v / .05) for v in t[i])) for i in range(4)) / 4)}")
one = [math.exp(v) for v in row]; has('{:.0%}, {:.0%}, {:.0%} and {:.0%}, almost a tie'.format(*(x / sum(one) for x in one)), f'only {math.e / (math.e + 3):.0%}')
for i, nme in enumerate(('kidney', 'drugs', 'alcohol', 'desmond, the right one')):
    v = list(row); v[i] += .01; z = -math.log(math.exp(v[3] / .05) / sum(math.exp(x / .05) for x in v)); has(f'{nme} {z:.3f}')
has('The right ones: ' + ', '.join(f(t[i][i]) for i in range(3)) + ' and ' + f(t[3][3]), f"from {f(row[3])} to {f(A['table'][3][3])}", f"from {f(row[1])} down to {f(A['table'][3][1])}")
# section 5
has(f"MiniLM as it was {nd('before')}", f"BM25 {nd('bm25 itself')}", f"MiniLM after our training {nd('leak all')} (+{p['leak all minus before']['300 ndcg@10']['diff']:.3f})", f"{nd('before', '135')} before, {nd('leak all', '135')} after", '196 ' + rg('leak all minus before', 'touched ndcg@10'), '104 ' + rg('leak all minus before', 'free ndcg@10'))
has(f"{nd('before')} before, {nd('plain')} after: {rg('plain minus before', '300 ndcg@10')}", f"for {top('plain')} of the 188 claims; before training it was {top('before')}", f"from {nd('unpaired before')} to {nd('unpaired plain')}", f"give {nd('leak')}, {rg('leak minus plain', '300 ndcg@10')}")
# section 6
if 'food' in m:
    has(f"BM25 {nd('bm25 itself', 'nfcorpus')} {nd('bm25 itself')}", f"MiniLM as it was {nd('before', 'nfcorpus')} {nd('before')}", f"fine-tuned on NFCorpus {nd('food', 'nfcorpus')} {nd('food')}", rg('food minus before', 'nfcorpus ndcg@10'), rg('food minus before', '300 ndcg@10'), f"{top('food')} of the 188 claims")
has(f"{cf['training questions kept']:,} training questions with {cf['pairs']:,} pairs", f"{cf['chosen']['updates']:,} steps with a learning rate of 0.00005")
nw = r['new documents']; g3 = lambda x: f"{x['diff']:+.3f} ({x['low'] + 1e-9:.3f} to {x['high'] + 1e-9:.3f})"
for t, lab in (('trained', 'documents used in training'), ('new', 'new documents')): o = nw[f'after, {t}']; has(f"{lab} {f(o['before'])} {f(o['score'])} {g3(o['gain'])}")
has(f"{f(nw['averaged, new']['before'])} {f(nw['averaged, new']['score'])} {g3(nw['averaged, new']['gain'])}", g3(nw['after, new, whole library']['gain']), g3(nw['averaged, new, whole library']['gain']), g3(nw['after, gain on trained minus gain on new']))
sh = r.get('shuffled pairs')
if sh: has(f"it reaches only {f(sh['mean'])}", f"for {sh['mean vectors subtracted'][1]} of the 188 claims instead of 2")
# section 7 and 8
for k in ('4', '32', '256'): v = ex['line-up'][k]; has(f"{k} {v['the marked abstract is first']:.0%} {f(v['mean loss'], 2)}")
x = ex['with one more column each']; has(f"from {f(x['mean loss, 4 columns'])} to {f(x['mean loss, 8 columns'])}", f"For {prep['mine']['an unmarked abstract beats every marked one, MiniLM']} of our 400 claims", f"{prep['clean']['thrown out of 4,000 candidates']} of 4,000 candidates", f"for {prep['clean']['the first candidate thrown out, of 400']} of the 400 claims")
print(n, 'phrases checked,', bad, 'missing'); sys.exit(bad > 0)
