"""Writes the rows of section 4's tables and the numbers of Fig. 3 from the lessons' own result files and this page's run. No number is typed here.
Run by build.sh: python3 -B mk_rows.py  (reads ../../*/src, runs/out.json; writes rows.json and parts/50_dz_data.js)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, '..', '..')
J = lambda p: json.load(open(os.path.join(T, p)))
def r1(x): x = round(x + 0.0, 1); return 0.0 if x == 0 else x
def num(x, d=1, plus=True):
    x = round(x, d); s = f'{abs(x):.{d}f}'
    return s if float(s) == 0 else ('&minus;' if x < 0 else '+' if plus else '') + s
def rng(v, d=1): return f'{num(v[0], d)} ({num(v[1], d, False)} to {num(v[2], d, False)})'
def verdict(v, up='more', dn='fewer', d=1):
    if round(v[1], d) > 0: return f'<span class="dz-v up">{up}</span>'
    if round(v[2], d) < 0: return f'<span class="dz-v dn">{dn}</span>'
    return '<span class="dz-v no">cannot tell</span>'
sure = lambda v: round(v[1], 1) > 0 or round(v[2], 1) < 0
def tr(cells, cls=''): return '<tr' + (f' class="{cls}"' if cls else '') + '>' + ''.join('<td' + (f' class="{c[2]}"' if len(c) > 2 else '') + (f' data-l="{c[0]}"' if c[0] else '') + f'>{c[1]}</td>' for c in cells) + '</tr>'
R = J('choosing_a_retrieval_design/src/runs/out.json'); N = J('fast_and_affordable/src/out/numbers.json')['work']
P, G = R['pairs'], R['right']
def own(name, a, b, pair, src):   # a step counted by runs/count.py
    p = P[pair]; g = {k: (G[a][k], G[b][k], [p[k]['diff'], *p[k]['linked']]) for k in ('300', '188', 'without evidence')}
    return dict(name=name, g={'300': g['300'], '188': g['188'], '112': g['without evidence']}, src=src)
def l20(name, arm):
    a, b, m = N['as it was']['right'], N[arm]['right'], N[arm]['minus as it was']
    return dict(name=name, g={k: (a[k], b[k], [m[k]['diff'], m[k]['low'], m[k]['high']]) for k in ('300', '188', '112')}, src='[[L20#fa-sm]]')
A = [own('Three abstracts found by words, instead of memory alone', 'memory, old prompt', 'bm25, old prompt (saved)', 'memory, old prompt -> bm25, old prompt (saved)', '[[L7#hy-pay]]'),
     own('Large reranker over the first hundred of the word list', 'start', 'words + reranker, old prompt', 'start -> words + reranker, old prompt', '[[L8#rk-wren]]'),
     own('Words and meaning merged, instead of words', 'bm25, old prompt (saved)', 'merged, old prompt (lesson 7)', 'bm25, old prompt (saved) -> merged, old prompt (lesson 7)', '[[L7#hy-pay]]'),
     own('Large reranker over the first ten of the merged list', 'merged, old prompt (lesson 7)', 'reranked, old prompt', 'merged, old prompt (lesson 7) -> reranked, old prompt', '[[L8#rk-wren]]'),
     own('The four-line prompt, on the merged list', 'merged, old prompt', 'merged, four lines', 'merged, old prompt -> merged, four lines', '[[L13#ga-form]]')]
Z = [own('', 'start', 'end', 'start -> end', ''), own('', 'words, four lines', 'end', 'words, four lines -> end', '')]   # Fig. 3 only: whole set-ups
S = [l20('One abstract instead of three', 'one passage'), l20('Verdict only, no reason', 'short answer'), l20('Abstracts cut down to their closest sentences', 'cut passages'), l20('A smaller model', 'small')]
def row(s):
    b = lambda k: f'<b>{s["g"][k][0]} to {s["g"][k][1]}</b>' if sure(s['g'][k][2]) else f'{s["g"][k][0]} to {s["g"][k][1]}'
    g = s['g']['300']
    return tr([('', s['name']), ('Right, of 300', f'{g[0]} to {g[1]}', 'n'), ('Of every 100', rng(g[2]), 'n'), ('All 300', verdict(g[2])), ('Of the 188', b('188'), 'n'), ('"Unable", of the 112'.replace('"', '&quot;'), b('112'), 'n'), ('From', s['src'])])
out = {'ROWS_A': '\n'.join(map(row, A)), 'ROWS_S': '\n'.join(map(row, S))}
# four whole set-ups: name, list, prompt, counts
rows = []
for n, a, l, p in (('Old start', 'start', 'words', 'older'), ('Recommended start', 'words, four lines', 'words', 'four-line'), ('Words and reranker', 'words + reranker, four lines', 'words, large reranker over 100', 'four-line'), ('Last set-up', 'end', 'words and meaning merged, large reranker over 10', 'four-line')):
    g = G[a]; assert g['188'] + g['without evidence'] == g['300']
    if a == 'end': d = 'itself'
    else: e = P[f'{a} -> end']['300']; v = [e['diff'], *e['linked']]; d = f'{rng(v)}<br>{verdict(v)}'
    rows.append(tr([('', f'<b>{n}</b>'), ('List', l), ('Prompt', p), ('Right, of 300', f"<b>{g['300']}</b>", 'n'), ('With evidence, of 188', str(g['188']), 'n'), ('&quot;Unable&quot;, of 112 without', str(g['without evidence']), 'n'), ('Last set-up minus this one', d, 'n'), ('Of 375 other claims', str(g['second, all']), 'n')]))
out['ROWS_E'] = '\n'.join(rows)
# lists
h = J('retrieval_pipeline/src/runs/out.json')['paired']['300']['rrf-minilm minus bm25']['ndcg@10']; c = J('colbert_and_splade/src/runs/extra.json')['paired']['300']; t = J('training_an_embedding_model/src/runs/results.json')['paired']['cleaned minus before']['300 ndcg@10']; f = J('fixing_the_question/src/runs/out/score.json')['diff']['300']
x = lambda d: (lambda e: [e['diff'], *e['linked']])(d.get('ndcg@10', d))
Lr = [('Words and meaning merged (RRF)', 'words alone', x(h), '[[L7#hy-pay]]'), ('Large reranker over the first ten', 'the merged list', x(c['merged, then large 10 minus merged']), '[[L8#rk-depth]]'),
      ('Small reranker over the first hundred', 'the merged list', x(c['merged, then small 100 minus merged']), '[[L8#rk-depth]]'), ('ColBERT in the large reranker\'s place', 'the large reranker', x(c['merged, then colbert 10 minus merged, then large 10']), '[[L9#cs-use]]'),
      ('MiniLM trained on clean pairs', 'MiniLM as it was', [t['diff'], t['low'], t['high']], '[[L4#te-leak]]'),
      ('Several wordings of the claim', 'the merged list', f['merged: wordings']['ndcg@10']['linked'], '[[L12#fq-multi]]'), ('A made-up answer searched as well (HyDE)', 'the merged list', f['merged: hyde + claim']['ndcg@10']['linked'], '[[L12#fq-hyde]]')]
out['ROWS_L'] = '\n'.join(tr([('', a), ('Against', b), ('nDCG@10', rng(v, 3), 'n'), ('The list is', verdict(v, 'better', 'worse', 3)), ('From', s)]) for a, b, v, s in Lr)
assert (sum(round(v[1], 3) > 0 for *_, v, _ in Lr), sum(round(v[2], 3) < 0 for *_, v, _ in Lr), len(Lr)) == (2, 1, 7)   # said in the box's title
# other questions
d = J('document_ingestion_and_multimodal/src/runs/out.json')['planned']['docling digital - pypdf digital']; ck = J('chunking/src/runs/out/answers.json'); m = J('long_context_and_memory/src/out/memory_counts.json'); q = J('tables_and_text_to_sql/src/runs/out/results.json'); ar = J('agentic_retrieval/src/runs/out/results.json'); tr5 = J('training_a_model_to_search/src/runs/results.json'); g = J('graphrag_and_structured_retrieval/src/runs/out/results.json'); cl = J('long_context_and_memory/src/out/claim_counts.json')['C']
pc = lambda v: [100 * z for z in v]
lh = lambda d: [d['diff'], d['low'], d['high']]
mv, ev = lh(m['diff']['all: full pieces minus full newest']), lh(cl['everything minus search']['the 188']['80'])
b4 = ar['4b']['bridge']; assert all(b4['arms'][a]['right'] == b4['arms'][a]['right, loose'] for a in ('loop', 'same', 'one15')); W = g['walk']; gc = g['claims']['188']
Br = [('A layout model reads the PDF, instead of copying its text', 'about tables in papers', (d['a'], d['b'], 'of 444'), pc([d['b minus a'][k] for k in ('mean', 'low', 'high')]), '[[L10#dt-ans]]', 0),
      ('Cut at the document\'s own breaks, instead of every 200 tokens', 'about long papers', (ck['f1']['windows-200']['report'], ck['f1']['own-200']['report'], 'F1'), ck['diff']['windows-200 -> own-200']['report'], '[[L11#ck-ans]]', 1),
      ('Search the old conversations in rounds, instead of sending the newest', 'about what a user said', (m['right']['all']['full newest'], m['right']['all']['full pieces'], 'of 136'), mv, '[[L16#lm-mem]]', 0),
      ('A database, instead of ten lines found by a search', 'counts, sums, &ldquo;the most&rdquo;', (q['wren']['top10']['rest'], q['wren']['sql_values']['rest'], 'of 30'), pc(q['wren diff']['sql_values - top10, rest']), '[[L18#tq-told]]', 0),
      ('wren, told to plan, searches with a tool, instead of one search with as many passages', 'chains through two texts', (W['arms']['same-C']['right'], W['arms']['loop-C']['right'], 'of 200'), W['paired']['loop-C minus same-C']['loose'], '[[L17#gw-test]]', 0),
      ('The same, against one search that reads as many tokens (15 passages)', 'chains through two texts', (W['arms']['one15']['right'], W['arms']['loop-C']['right'], 'of 200'), (lambda v: [-v[0], -v[2], -v[1]])(W['paired']['one15 minus loop-C']['loose']), '[[L17#gw-test]]', 0),
      ('A newer, smaller model with the tool, instead of one search with as many passages', 'chains through two texts', (b4['arms']['same']['right, loose'], b4['arms']['loop']['right, loose'], 'of 200'), b4['paired']['loop minus same, right']['range'], '[[L14#tl-pay]]', 0),
      ('The same, against one search with 15 passages', 'chains through two texts', (b4['arms']['one15']['right, loose'], b4['arms']['loop']['right, loose'], 'of 200'), b4['paired']['loop minus one15, right']['range'], '[[L14#tl-pay]]', 0),
      ('A model trained to search, instead of one search with 12 passages', 'chains and comparisons', (100 * tr5['final']['b1 rag12']['f1'][0], 100 * tr5['final']['b1 tool']['f1'][0], 'F1'), pc(tr5['paired']['b1 tool minus b1 rag12']['f1']), '[[L15#ts-base]]', 1),
      ('A walk through a graph, instead of one search with 15 passages', 'chains through two texts', (W['arms']['one15']['right'], W['arms']['g15']['right'], 'of 200'), W['paired']['g15 minus one15']['right'], '[[L17#gw-test]]', 0),
      ('Reports from the graph, instead of three abstracts', 'wren\'s 188 claims', (gc['right']['search'], gc['right']['graph'], 'of 188'), gc['graph minus search'], '[[L17#gw-judge]]', 0),
      ('80 abstracts in the prompt, instead of the first three', 'wren\'s 188 claims', (cl['right']['the 188']['80|search'], cl['right']['the 188']['80|everything'], 'of 188'), ev, '[[L16#lm-vs]]', 0)]
if __name__ == '__main__':
    def rb(a, qn, w, v, s, f1): z = (lambda y: f'{y:.1f}') if f1 else str; return tr([('', a), ('Questions', qn), ('Before, after', f'{z(w[0])} to {z(w[1])}' + (', F1' if f1 else ' ' + w[2]), 'n'), ('Of every 100', rng(v), 'n'), ('Right answers', verdict(v, 'better' if f1 else 'more', 'worse' if f1 else 'fewer')), ('From', s)])
    out['ROWS_B'] = '\n'.join(rb(*b) for b in Br)
    json.dump(out, open(f'{H}/rows.json', 'w'), indent=1, ensure_ascii=False)
    short = ['texts, not memory', 'reranker over 100', 'merged, not words', 'reranker over 10', 'four-line prompt', 'old start to last', 'recomm. to last', 'one abstract', 'verdict only', 'cut abstracts', 'smaller model']
    fig = [{'n': n, **{k: [r1(z) for z in s['g'][k][2]] for k in ('300', '188', '112')}} for n, s in zip(short, A + Z + S, strict=True)]
    open(f'{H}/parts/50_dz_data.js', 'w').write('// written by mk_rows.py from the lessons\' result files: difference, low, high, of every hundred claims\nwindow.DZD=' + json.dumps(fig) + ';\n')
