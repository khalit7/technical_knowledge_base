"""Run by build.sh. Without arguments: writes parts/50_fa_data.js (what the figures need of out/numbers.json, out/cache.json, out/tokens.json and inputs/prices.json).
With "code": copies stdin to stdout and fills the slots: runs/bill.py and its real output, the load table of A8, the reading time."""
import contextlib, html, io, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(f'{H}/{f}.json')); o, c, t, P = J('out/numbers'), J('out/cache'), J('out/tokens'), J('inputs/prices')
RATES = {'1': (2, 4, 6, 8, 10, 12, 14, 0), '6': (6, 8, 10, 12, 14, 0), '0': (6, 10, 14, 20)}; SHOW = {'1': (2, 4, 6, 8, 10), '0': (6, 10, 14, 20)}; WHO = {'1': 'one claim at a time', '6': 'up to six claims together', '0': 'no reranker'}
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/bill.py').read().strip('\n'); b = io.StringIO(); s = sys.stdin.read(); r = J('reading_time'); f = lambda x: f'{x:.2f}' if x < 10 else f'{x:.0f}'
    with contextlib.redirect_stdout(b): exec(src, {})
    rows = ''.join(f'<tr><td>{WHO[k]}</td><td class="n">{"all 1,000 at once" if v == 0 else v}</td>' + ''.join(f'<td class="n">{f(o["load"][f"{k}|{v}"][a][z])}</td>' for a, z in (('first word, s', 'median'), ('first word, s', 'p95'), ('last word, s', 'median'), ('last word, s', 'p95'), ('waits for the reranker, s', 'median'))) + f'<td class="n">{1000 * o["load"][f"{k}|{v}"]["the server's own clock"]["between tokens, mean s"]:.0f} ms</td></tr>' for k in RATES for v in RATES[k])
    a8 = '<div class="tw"><table class="fa-t fa-wide"><thead><tr><th>reranker</th><th class="n">requests a second</th><th class="n">first word, median</th><th class="n">first word, p95</th><th class="n">last word, median</th><th class="n">last word, p95</th><th class="n">wait for the reranker, median</th><th class="n">between two tokens, mean</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
    for a, x in (('@@CODE@@', html.escape(src, quote=False)), ('@@OUT@@', html.escape(b.getvalue().strip('\n'), quote=False)), ('@@LOADTABLE@@', a8), ('@@READ@@', r['read']), ('@@ADV@@', r['adv'])): s = s.replace(a, x)
    sys.stdout.write(s); sys.exit()
d = {}; e = o['the self-harm claim']; S = {k: 1000 * v for k, v in e['stages'].items()}; at = 0; one = []; b = 1000 * e['before wren']
for name, ms in (('question into a vector', S['vector']), ('two searches, merging', S['by meaning'] + S['by words'] + S['merge']), ('reranking ten', S['rerank']), ('wren reads', 1000 * e['first']), ('wren writes', 1000 * (e['last'] - e['first']))): one.append({'name': name, 'from': round(at, 2), 'to': round(at + ms, 2)}); at += ms
assert abs(at - b - 1000 * e['last']) < 1; d['one'] = one
k = o['calm1']; d['last'] = [round(x, 2) for x in k['last word of every claim']]; z = k['last word, s']; d |= {'lo': .35, 'bin': .05, 'p50': z['median'], 'mean': z['mean'], 'p95': z['p95']}
d['rr'] = t['reranker, mean']; short = lambda n: n.split(' (')[0]; d['prices'] = {'llm': [{'name': short(x['name']), 'in': x['in'], 'out': x['out']} for x in P['llm_per_mtok']], 'rerank': next(x['usd_per_mtok'] for x in P['rerank'] if x['name'] == 'Voyage rerank-3')}
h = P['llm_per_mtok'][0]; NAMES = {'as it was': 'as it was', 'one passage': 'one passage', 'cut passages': 'cut passages', 'short answer': 'short answer', 'small': 'smaller model'}
d['work'] = [{'name': NAMES[n], 's': o['work'][n]['last word, s']['median'], 'r': o['work'][n]['right']['300'], 'u': round((o['work'][n]['in'] * h['in'] + o['work'][n]['out'] * h['out']) / 1e3, 4), **({'other': 1} if n == 'small' else {})} for n in NAMES]
d['prefix'] = {'claim': 24, 'fixed': 2160, 'pass': 1119}
keys = {'SciFact': ('opposite', 'right', 'no verdict, same abstract', 'something else'), 'BANKING77': ('another subject', 'same subject')}
d['cache'] = {n: {'n': c['questions'][n], 'at': {str(float(i)): [round(v[x], 1) for x in keys[n]] for i, v in c[n]['only misses are stored, mean of 5 orders'].items()}} for n in keys}
for n in keys: d['cache'][n]['max'] = max(max(v) for v in d['cache'][n]['at'].values())
d['load'] = {m: [{'rate': r, 'p50': o['load'][f'{m}|{r}']['first word, s']['median'], 'p95': o['load'][f'{m}|{r}']['first word, s']['p95']} for r in SHOW[m]] for m in SHOW}
open(f'{H}/parts/50_fa_data.js', 'w').write('// written by src/build_data.py from src/out/*.json and src/inputs/prices.json; do not edit by hand\nwindow.FAD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
# the Cost calculator tab: today's prices and the defaults of its illustration
D = dict(queries_month=1_000_000, n_chunks=10_000_000, chunk_tok=256, churn=0.05, dims=1536, q_tok=30, K=30, k=5, sys_tok=600, sys_cached=1, out_tok=200)
open(f'{H}/parts/59_prd_data.js', 'w').write('// written by src/build_data.py from src/inputs/prices.json; do not edit by hand\nwindow.PRD=' + json.dumps({'prices': P, 'costdef': D}, separators=(',', ':'), ensure_ascii=False) + ';\n')
