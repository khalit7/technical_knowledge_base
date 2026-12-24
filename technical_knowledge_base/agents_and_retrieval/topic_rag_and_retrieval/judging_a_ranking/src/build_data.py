"""Run by build.sh. Without arguments: writes parts/50_js_jr_data.js (what the figures need of runs/out.json).
With "code": copies stdin to stdout and fills the slots: the code of runs/rank.py, its real output, the table of paired differences, the reading time."""
import contextlib, html, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); o = json.load(open(f'{H}/runs/out.json'))
SHOWN = """>>> tiny = "placenta menopause men jail newborn needs gut".split()
>>> recall(tiny, {"newborn"}, 3), reciprocal_rank(tiny, {"newborn"})
>>> round(ndcg(tiny, {"newborn"}), 3)
>>> full, marked = range(1, 37), {3, 5, 11, 36}
>>> recall(full, marked, 3), round(precision(full, marked, 3), 3)
>>> round(reciprocal_rank(full, marked), 3), round(ndcg(full, marked), 3)"""
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/rank.py').read().strip('\n'); ns = {}; exec(src, ns); res = []
    for l in SHOWN.split('\n'):
        res.append(html.escape(l, quote=False)); c = l[4:]
        try: res.append(html.escape(repr(eval(c, ns)), quote=False))
        except SyntaxError: exec(c, ns)
    h = lambda x: 100 * x + (1e-9 if x >= 0 else -1e-9)   # halves away from zero
    f = lambda v: (f"{h(v['diff']):+.1f} ({h(v['low']):.1f} to {h(v['high']):.1f})").replace('+-', '-').replace(' -0.0 ', ' 0.0 ').replace('(-0.0 ', '(0.0 ').replace('-', '−').replace('−0.0 (', '0.0 (').replace('+0.0 (0.0 to 0.0)', '0, the same hundred')
    N = {'minilm minus bm25': 'MiniLM minus BM25', 'bge minus bm25': 'bge-small minus BM25', 'qwen3 minus bm25': 'Qwen3 minus BM25', 'qwen3 minus bge': 'Qwen3 minus bge-small', 'rrf-minilm minus bm25': 'joined minus BM25', 'bm25+qwen3-rr minus rrf-minilm': 'reordered minus joined', 'bm25+qwen3-rr minus bm25': 'reordered minus BM25'}
    M = ('hit@1', 'recall@3', 'recall@10', 'recall@100', 'mrr@10', 'ndcg@10'); rows = []
    for t, d in (('the 300', o['paired']['300']), ('the 188', o['paired']['188']), ('the 320 other claims', o['fresh claims']['paired'])):
        rows.append(f'<tr class="on"><td colspan="7"><b>{t}</b></td></tr>'); rows += [f'<tr><td>{N[p]}</td>' + ''.join(f'<td class="n">{f(v[m])}</td>' for m in M) + '</tr>' for p, v in d.items()]
    t = json.load(open(f'{H}/reading_time.json')); s = sys.stdin.read()
    for a, b in (('@@CODE@@', html.escape(src, quote=False)), ('@@OUT@@', '\n'.join(res)), ('@@PAIRS@@', '\n'.join(rows)), ('@@READ@@', t['read']), ('@@ADV@@', t['adv'])): s = s.replace(a, b)
    sys.stdout.write(s); sys.exit()
P = o['paired']['188']['bm25+qwen3-rr minus rrf-minilm']; b = o['bm25 first marked at']['188']; R = o['full row']['by ranker']
d = {'diffs': o['minilm minus bm25, nDCG@10, the 188']['each, sorted'], 'pair': [[m, l, P[m]['diff'], P[m]['low'], P[m]['high']] for m, l in (('recall@3', 'recall@3'), ('ndcg@10', 'nDCG@10'), ('recall@10', 'recall@10'), ('recall@100', 'recall@100'))],
     'first': [[str(i), b[str(i)]] for i in (1, 2, 3)] + [['4 to 10', sum(b[str(i)] for i in range(4, 11))], ['not in ten', b['not in the ten']]],
     'hole': {n: {'marked': R[n]['marked at'], 'hole': R[n]['the hole at'], 'ndcg': [R[n]['metrics']['ndcg@10'], R[n]['with the hole marked']['ndcg@10']]} for n in ('bm25', 'minilm')}}
assert sum(x[1] for x in d['first']) == 188 and len(d['diffs']) == 188
open(f'{H}/parts/50_js_jr_data.js', 'w').write('// written by src/build_data.py from src/runs/out.json; do not edit by hand\nwindow.JRD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
