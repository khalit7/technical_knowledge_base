"""Compare the page's numbers with the recorded runs. Usage (from anywhere): python3 -B check_numbers.py
Every (phrase, value) pair: the value is formatted from runs/out.json or the world's numbers.json and the phrase must be in the built page's text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{H}/runs')
o = json.load(open(f'{H}/runs/out.json')); w = json.load(open(f'{H}/../../src/world/numbers.json')); T = w and json.load(open(f'{H}/../../src/world/out/tiny.json'))
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(f'{H}/../index.html').read(), flags=re.S)
s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-')
bad = 0; n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if re.sub(r'\s+', ' ', p) not in s: bad += 1; print('NOT ON PAGE:', p)
c = lambda x: f'{x:,}'; r = lambda x, d=3: f'{x:.{d}f}'
def pts(d): return f"{100*d['diff']:+.1f} points ({100*d['low']:.1f} to {100*d['high']:.1f})"
def nd(d, sign='+'): return f"{d['diff']:{sign}.3f} ({d['low']:.3f} to {d['high']:.3f})"
L = o['library']
has(c(L['words before stop words']), c(L['words after']), c(L['different words']), c(L['entries']), c(L['in one abstract only']) + ', stand in a single abstract', r(L['average length'], 1),
    f"{L['entries read per claim, mean']:,.0f} entries", f"{L['entries read per claim, mean']:,.0f} and {L['median']:,}", f"{L['abstracts met per claim, mean']:,.0f} of 5,183",
    '; '.join(f'{a} {c(b)}' for a, b in L['longest lists'][:5]), '31, 153, 1,121; 164.0')
x = o['example']['self-harm']; has(c(x['found']) + ' of the 5,183', c(5183 - x['found']) + ' were never touched', f"({x['df']['prison']} abstracts, idf {r(x['idf']['prison'])})")
i = L['idf']['birth-weight']; has(f"\"cancer\" {r(i['cancer'])}, \"more\" {r(i['more'])}")
b = [v for k, v in o['example'].items() if 'lowest' in v][0]; has(f"from {r(b['lowest'], 1)} to {r(b['highest'], 1)}")
for name, k in (('polym', 9), ('nutrit', 62), ('cardiovascular', 181), ('mortal', 253), ('reduc', 812)):
    v = o['spelling']['polymeal']; assert v['df'][name] == k; has(f"{name} {k} {r(v['idf'][name])}")
P = o['spelling']['polymeal']['idf']; has(f"{r(P['polym'])} + {r(P['reduc'])} + {r(P['cardiovascular'])} = {r(P['polym']+P['reduc']+P['cardiovascular'])}", f"= {r(P['reduc']+P['cardiovascular']+P['mortal'])}")
for cl, st in o['tiny']['claims'].items():
    if cl != 'obesity':
        for d, v in st['steps']["Lucene's (k1 1.2, b 0.75)"][:2]: has(r(v))
        for d, v in st['steps']['BM25 (k1 0.9, b 0.4)'][:3 if cl[0] == 'b' else 2]: has(r(v))
has('5.056', '1.919', f"{o['tiny']['claims']['self-harm']['entries read']} entries out of 92")
def find(k, d=o):   # the ladder's table, wherever measure.py put it
    if isinstance(d, dict):
        for a, v in d.items():
            if a == k: return v
            q = find(k, v)
            if q is not None: return q
A = o['steps']; rows = [v for v in A.values() if isinstance(v, dict) and 'of 188' in v]
for k in ('count', 'rare counts more', 'repeats count less (k1 0.9)', 'BM25 (k1 0.9, b 0.4)'): has(f"{A[k]['of 188']['hit@3']} {A[k]['of 188']['hit@10']}")
v = A['every mention counts']['of 188']; has(f"for only {v['hit@3']}"); v = A["Lucene's (k1 1.2, b 0.75)"]['of 188']; has(f"{v['hit@3']} in the first three and {v['hit@10']} in the first ten")
pr = A['paired (over the 300; (188): over the 188)']
for k in ('rare counts more minus count', 'repeats count less (k1 0.9) minus rare counts more', 'BM25 (k1 0.9, b 0.4) minus repeats count less (k1 0.9)'): has(pts(pr[k]['hit@3 (188)']))
v = pr["Lucene's (k1 1.2, b 0.75) minus BM25 (k1 0.9, b 0.4)"]['hit@3 (188)']; has(pts(v))
rv = o['review']; q3 = rv['count, first three of the 188, ties at random']; has(f"{q3['expected']:.1f} on average", f"from {q3['least']} to {q3['most']}", f"{rv['abstracts with a letter outside a to z']} of the 5,183", f"{rv['statin, 7 mentions against 1 in the same abstract (111 tokens)']:.1f} times as much", f"about {round(rv['checks per claim']['every abstract: 5,183 x claim words'], -2):,}")
pi = rv['polymeal, idf alone']; assert pi['rank of the marked abstract'] == [1] and pi['abstracts with three words'] == 21; has(f"the next has {pi['best of the others with three']:.3f}")
rw = {k: {d: r_ for r_, d in v['marked ranks']} for k, v in rv['rewritten claims'].items()}; assert (rw['birth weight']['27123743'], rw['birthweight']['27123743'], rw['both spellings']['27123743'], rw['both spellings']['16322674']) == (36, 1, 5, 8); has('they come 5th and 8th')
for name, d in json.JSONDecoder().raw_decode((lambda x: x[x.index('RGW_DATA=') + 9:])(open(f'{H}/../../src/world/world_data.js').read()))[0]['passages'].items(): has(d['text'])
tk = o['tokens']; q = tk['paired (over the 300; (188): over the 188)']
has(f"{100*q[chr(119)+'ren'+chr(39)+'s minus no stemming']['hit@3 (188)']['diff']:.1f} points (1.1 to 5.9)")
for k, v in tk.items():
    if isinstance(v, dict) and 'entries' in v: has(f"{r(v['ndcg@10 (300)'])} {v['of 300']['hit@10']} {c(v['different words'])} {c(v['entries'])}")
for k, lab in (('no stemming',) * 2, ('stop words kept',) * 2, ('neither', 'no stemming, stop words kept'), ('one-character words dropped',) * 2): has(nd(q["wren's minus " + k]['ndcg@10'], ''))
has('73 of the 300', '26 of the 300')
g = o['grid']; has(nd(g['paired']['best on train minus wren']['ndcg@10']), '+0.0075 (-0.0024 to 0.0173)', pts(g['paired']["Lucene's minus wren"]['hit@10']).replace('+', '+'), f"{len(g['test'])} pairs", r(g['best on test'][1]))
for k, v in o['variants'].items():
    if isinstance(v, dict): has(f"{r(v['ndcg@10 (300)'])} {v['of 300']['hit@10']}")
f = o['fields']; has(f"{r(f['test']['ndcg@10 (300)'])} against 0.676, {nd(f['minus one field']['ndcg@10'])}", pts(f['minus one field']['hit@3 (188)']))
t = o['time']; has('167 ms', '3.6 ms', '0.85 ms', '0.17 ms'); assert round(t['the index, plain Python (bm25.py)']['median'], 2) == .85 and round(t['the index, scores computed before (scipy)']['median'], 2) == .17
sp = o['spelling']; assert sp['BCL-2']['marked ranks as written'][0][0] == 72 and sp['BCL-2']['marked ranks changed'][0][0] == 2
m = {a[1]: a[0] for a in sp['birthweight']['marked ranks changed']}; assert m['27123743'] == 1 and m['16322674'] == 45, m
for d in o['example']['statins']['rows'][:1] + [d for d in o['example']['statins']['rows'] if d['marked']][:1]:
    has(f"{d['length']} " + ' '.join(f"({d['parts'][k][0]}) {r(d['parts'][k][1])}" if k in d['parts'] else '0' for k in ('statin', 'decreas', 'blood', 'cholesterol')) + f" {r(d['score'])}")
y = o['example']['statins']; has(*(f"{k if k != 'statin' else 'statin (in'} {'(' if k != 'statin' else ''}{y['df'][k]}{' abstracts, idf' if k == 'statin' else ';'} {r(y['idf'][k])}" for k in ('statin', 'decreas', 'blood', 'cholesterol')))
print(n, 'phrases checked,', bad, 'missing'); sys.exit(bad > 0)
