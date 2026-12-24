"""The page's numbers against runs/out.json. Usage (from anywhere): python3 -B check_numbers.py
Each phrase is formatted from the runs and must be in the built page's text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); o = json.load(open(f'{H}/runs/out.json'))
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(f'{H}/../index.html').read(), flags=re.S); s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-')
bad = n = 0
def has(*ps):
    global bad, n
    for p in ps:
        n += 1
        if p not in s: bad += 1; print('NOT ON PAGE:', p)
r = lambda x, d=3: f'{x + 1e-9:.{d}f}'; sg = lambda x: ('+' if x > 0 else '-') + r(abs(x)); iv = lambda v: f"{sg(v['diff'])} ({'-' if v['low'] < 0 else ''}{r(abs(v['low']))} to {'-' if v['high'] < 0 else ''}{r(abs(v['high']))})"
F = o['full row']; B = F['by ranker']; b = B['bm25']; m = B['minilm']; t = o['tiny row']
assert b['marked at'] == [3, 5, 11, 36] and b['the hole at'] == 1 and m['the hole at'] == 16 and m['marked at'] == [1, 2, 4, 5] and t['ranked'].index('newborn') == 4 and not o['hole marked for']
has(f"0.5 + 0.387 = {r(b['dcg'])}", f"1 + 0.631 + 0.5 + 0.431 = {r(F['ideal dcg'])}", f"{r(b['dcg'])} / {r(F['ideal dcg'])} = {r(b['metrics']['ndcg@10'])}", f"from {r(F['ideal dcg'])} to {r(F['ideal dcg, five'] )}")
has(f"nDCG@10 rises from {r(b['metrics']['ndcg@10'])} to {r(b['with the hole marked']['ndcg@10'])}", f"falls from {r(m['metrics']['ndcg@10'])} to {r(m['with the hole marked']['ndcg@10'])}", f"nDCG@10 = {r(t['bm25']['ndcg@10'])}", f"is +{r(m['metrics']['ndcg@10'] - b['metrics']['ndcg@10'])} for this claim")
assert o['tiny means, bm25']['mrr@10'] == .4 and list(o['tiny means, bm25']['reciprocal ranks'].values()) == [1, .2, 0]
g = lambda x: '0' if x == 0 else re.sub(r'0+$', '', r(x)) if r(x).endswith('0') else r(x)
for k in ('3 and 5', '2 and 3', '3 and 4', '5 and 9', '10 and 11'): v = o['swaps'][k]; has(' '.join([k] + [g(v[x]) for x in ('recall@3', 'recall@10', 'rr@10', 'ndcg@10')]))
A, C = (o['means'][k] for k in ('300', '188'))
for x, y in (('hit@3', 'hit@3'), ('recall@3', 'recall@3'), ('mrr@10', 'MRR@10'), ('ndcg@10', 'nDCG@10')): has(f"{y} {r(A['bm25'][x])} {r(C['bm25'][x])}")
f1 = o['bm25 first marked at']['188']; has(f"place 1 for {f1['1']}, place 2 for {f1['2']}, place 3 for {f1['3']}, places 4 to 10 for {sum(f1[str(i)] for i in range(4, 11))}, not in the first ten for {f1['not in the ten']}", f"for only {round(112 * o['the 112']['bm25']['hit@3'])} of them", f"137 / 188 = {r(f1['1'] / 188)}")
d = o['minilm minus bm25, nDCG@10, the 188']; has(f"MiniLM is better on {d['higher']}, BM25 on {d['lower']}, and on {d['the same']} they are equal"); q = o['half widths, nDCG@10, the 188']; has(f"±{r(q['the paired difference'])} with pairs", f"it would be ±{r(q['if the claims were not paired'])}")
P = {k: o['paired'][k]['minilm minus bm25']['ndcg@10'] for k in ('300', '188')}; has(iv(P['188']), iv(o['fresh claims']['paired']['minilm minus bm25']['ndcg@10']), f"nDCG@10 is {r(C['minilm']['ndcg@10'])}, and BM25's is {r(C['bm25']['ndcg@10'])}")
W = o['paired']['188']['bm25+qwen3-rr minus rrf-minilm']; V = o['paired']['300']['bm25+qwen3-rr minus rrf-minilm']
for x, y in (('recall@3', 'recall@3'), ('ndcg@10', 'nDCG@10'), ('recall@100', 'recall@100')): has(f"{y} {r(C['bm25+qwen3-rr'][x])} {r(C['rrf-minilm'][x])} {iv(W[x])}")
has(iv(W['recall@10'])); w = o['wren']; assert w['hit@3 of 188'] == {'bm25': 167, 'rrf-minilm': 166}
num_150 = json.load(open(f'{H}/../../src/world/numbers.json'))['answers']['values']['by how']['bm25, forced']['right of 188']; z = json.load(open(f'{H}/runs/answers_reordered.json')); BL, PA, LK = z['by list'], z['paired'], z['linked claims drawn together']; p1 = lambda x: f'{100 * x + (1e-9 if x > 0 else -1e-9):.1f}'.replace('-0.0', '0.0'); rg = lambda v: f"({p1(v['low'])} to {p1(v['high'])})"
for l, k, c in (('BM25', 'bm25', 'bm25'), ('joined', 'joined', 'rrf-minilm'), ('reordered', 'reordered', 'bm25+qwen3-rr')): has(f"{l} {r(C[c]['recall@3'])} {BL[k]['right of 188']}")
q = lambda s_, n_: PA[s_][n_]; a_, b_, c_ = 'reordered minus bm25', 'reordered minus joined', 'joined minus bm25'
LS = ('bm25', 'rrf-minilm', 'bm25+qwen3-rr'); assert all(C[LS[0]][m_] < C[LS[1]][m_] < C[LS[2]][m_] for m_ in ('ndcg@10', 'hit@1', 'precision@3', 'mrr@10', 'recall@10')); assert [round(10 * (1 - C[x]['precision@10'])) for x in ('bm25', 'minilm')] == [9, 9]
has(iv(o['paired']['188']['rrf-minilm minus bm25']['recall@3']))
has(f"wins {q('188', a_)['gained']} claims and loses {q('188', a_)['lost']}: {p1(q('188', a_)['diff'])} more right of 100 ({p1(q('188', a_)['low'])} to {p1(q('188', a_)['high'])},", f"wren gets {BL['bm25']['right of 300']} right with BM25, {BL['joined']['right of 300']} joined, {BL['reordered']['right of 300']} reordered", f"{p1(q('300', a_)['diff'])} more of 100 {rg(q('300', a_))}, {q('300', a_)['gained']} claims won and {q('300', a_)['lost']} lost", f"{p1(q('188', b_)['diff'])} more on the 188 {rg(q('188', b_))}; on the 300, {p1(q('300', b_)['diff'])} {rg(q('300', b_))}", f"{p1(q('188', c_)['diff'])} more of 100 on the 188 {rg(q('188', c_))}; on the 300, {p1(q('300', c_)['diff'])} {rg(q('300', c_))}")
has(', '.join(str(BL[k]['unable, of the 112']) for k in BL), f"{p1(LK['300'][a_]['diff'])} {rg(LK['300'][a_])}")
assert num_150 == 150; v_ = P['188']; assert .035 < v_['diff'] - v_['low'] < .045 and .035 < v_['high'] - v_['diff'] < .045
y = z['the claims that changed, of the 188']; g_ = y['bm25 to reordered']['gained']; assert [g_[x] for x in ('claims', 'a marked abstract only with the reordered list', 'in both', 'in neither')] == [17, 3, 9, 5] and y['bm25 to reordered']['lost']['claims'] == 1 and [y['joined to reordered'][x]['claims'] for x in ('gained', 'lost')] == [10, 2]; assert z['verdicts that differ when answered again']['bm25']['of 300'] == 0
for n_, s_ in LK.items():
    if n_ in PA: assert all((s_[x]['low'] > 0) == (PA[n_][x]['low'] > 0) for x in s_)
e = o['reordered minus joined, linked claims together, the 188']; has(*(f"{l} {'+' if e[x]['diff'] > 0 else ''}{p1(e[x]['diff'])} {rg(e[x])}" for x, l in (('recall@3', 'recall@3'), ('ndcg@10', 'nDCG@10'), ('recall@100', 'recall@100'))))
a = o['average precision']; has(f"/ 4 = {r(a['full row'])}", f"{r(a['MAP, bm25, the 300'])} on the 300 and {r(a['MAP, bm25, the 188'])} on the 188; MiniLM's is {r(a['MAP, minilm, the 300'])} and {r(a['MAP, minilm, the 188'])}")
e = o['dcg of 2002']; has(', '.join(f'{x:g}' for x in e['example']), f"earn {e['full row']} by the old rule")
for k, l in (('bm25', 'BM25'), ('minilm', 'MiniLM'), ('bge', 'bge-small'), ('qwen3', 'Qwen3-Embedding-0.6B')): v = o['nfcorpus, two gains'][k]; has(f"{l} {v['gain = grade']:.4f} {v['gain = 2^grade - 1']:.4f}")
c = o['best possible']; has(f"only {r(c['300']['precision@3'])} in mean precision@3 ({r(c['188']['precision@3'])} on the 188)", f"the ceiling is {r(c['300']['precision@10'])} on the 300, and BM25 has {r(A['bm25']['precision@10'])}", f"BM25's {r(A['bm25']['precision@3'])} ({r(C['bm25']['precision@3'])})")
k = o['subsets of the 300 that pick the same winner']; has(f"lead of {r(k['lead over the next'])}", f"in {100 * k['50']:.0f}% of the draws, 100 claims in {100 * k['100']:.0f}%, 200 claims in {100 * k['200']:.0f}%")
has('Qwen3 minus bge ' + iv(o['paired']['300']['qwen3 minus bge']['ndcg@10']), iv(o['nfcorpus, qwen3 minus bge, nDCG@10'])); has('277 claims have one marked abstract, 14 have two, 4 have three, 3 have four and 2 have five'); assert list(o['marks']['300'].values()) == [277, 14, 4, 3, 2]
e = o['minilm minus bm25, nDCG@10, linked claims together']; pt = lambda v: f"{100 * v['diff']:.1f} ({100 * v['low']:.1f} to {100 * v['high']:.1f})"; has(*(pt(v) for v in e.values()), f"in groups too ({e['the 188']['groups']} of them)")
e = o['the 112, reordered minus joined']; has('nDCG@10 ' + iv(e['ndcg@10']), 'recall@100 ' + iv(e['recall@100'])); assert len(o['changing places']['188']['any two measures, both clear']) == 6 and all('bm25+qwen3-rr' in x for x in o['changing places']['188']['any two measures, both clear'])
e = o['the joined list with trec_eval ties, nDCG@10']; has(f"nDCG@10 is {r(e['188']['mean'])} on the 188 by trec_eval's rule, not {r(C['rrf-minilm']['ndcg@10'])} ({r(e['300']['mean'])}, not {r(A['rrf-minilm']['ndcg@10'])}, on the 300)", iv(e['188']['reordered minus joined']))
print(f'{n} phrases, {bad} missing'); sys.exit(bad > 0)
