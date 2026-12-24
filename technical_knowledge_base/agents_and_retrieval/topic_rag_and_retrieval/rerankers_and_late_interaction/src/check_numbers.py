"""The lesson's numbers against runs/*.json: every number below must be in the Reading text, and must equal the recorded value after rounding.   python3 -B check_numbers.py"""
import html, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(f'{H}/runs/{f}')); o, p, g, c = J('out.json'), J('pair.json'), J('timing_gpu.json'), J('timing_cpu.json')
t = open(f'{H}/../index.html').read(); t = t[t.index('id="t-read"'):t.index('id="t-adv"')]; t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))); bad = 0; n = 0
def has(s, why):
    global bad, n; n += 1
    if s not in t: bad += 1; print('NOT IN TEXT', repr(s), why)
s3 = lambda v: f'{v:.3f}'; mi = lambda v: f'{v:.2f}'.replace('-', '−'); sg = lambda v: ('+' if v > 0 else '−') + f'{abs(v):.3f}'
def ran(r): a, b = r.get('linked') or r['plain']; return f"{sg(r['diff'])} ({s3(a).replace('-', '−')} to {s3(b).replace('-', '−')})"
M = o['means']
for k in ('188', '300', '320', 'NFCorpus'):
    m = M[k]['merged']; has(' '.join(s3(m[x]['ndcg@10']) for x in ('as it was', 'small 100', 'large 100')), 'section 6 ' + k)
    d = o['K = 100 minus K = 10 (not planned)'][k]; [has(ran(d[f'{x} on merged']['ndcg@10']), f'100 minus 10, {k} {x}') for x in ('small', 'large')]
m = M['188']['merged']
for K in (10, 30, 100): has(f"{m[f'large {K}']['first three']} {s3(m[f'large {K}']['ndcg@10'])} {s3(m[f'small {K}']['ndcg@10'])}", f'depth {K}')
q = o['a marked abstract in the first K, of the 188']; has(' '.join(str(q['words'][x]) for x in ('3', '10', '20', '100')), 'ceiling words'); has(' '.join(str(q['merged'][x]) for x in ('3', '10', '20', '100')), 'ceiling merged')
for K in ('10', '20', '50'): v = o['birth weight, ceiling'][K]; has(f"{s3(v['best nDCG@10'])} {s3(v['large reranker reaches'])}", 'birth weight ' + K)
w = p['MiniLM']; has(s3(w['whole abstract'][0]), 'cosine'); has(s3(w['title and sentences alone'][5][1]), 'sentence'); has(s3(p['the sentence taken out']['cosine']), 'without'); has(mi(p['the sentence taken out']['small'][1]), 'small without'); has(mi(p['view']['score']), 'small'); has(f"{len(p['view']['tokens'])} tokens", 'tokens')
for a in ('742', '743'): v = p['opposites']['macrolides'][a]; has(f"{mi(v['small'])} {mi(v['large'])}", a)
b = o['score as a probability']; x = b['188 large']['above 0.9']; has(str(x['pairs']), 'pairs above .9'); has(f"{x['marked']} are marked", ''); has(f"{100 * x['share']:.0f}%", ''); has(f"{100 * b['188 small']['above 0.9']['share']:.0f}%", '')
z = o['nothing found']['large']; has(f"{z['188: passed with, refused without'][0]} of 184", ''); has(f"{z['188: passed with, refused without'][1]} of 184", ''); has(mi(z['threshold chosen on the 320'] + 1e-9), 'limit'); has(f"only {z['at 0.5: passed with, refused without, 188'][1]} of", '')
u = g['ms per claim']; has(f"{u['small, K = 10'][0] / 1000:.3f} s {u['large, K = 10'][0] / 1000:.2f} s", 'time 10'); has(f"{u['small, K = 100'][0] / 1000:.3f} s {u['large, K = 100'][0] / 1000:.2f} s", 'time 100'); has(f"{sorted(g['whole library, one claim, small, seconds'])[1]:.1f} s {min(g['whole library, one claim, large, seconds']):.1f} s", 'library')
has(f"{2.08 / 5183 * 1e6 / 60:.0f} minutes {26.5 / 5183 * 1e6 / 60:.0f} minutes", 'a million'); assert abs(c['ms per claim']['10'][0] / 1000 - .4) < .05
if 'wren' in o:
    w = o['wren']; h = lambda r: f"{100 * r['diff']:.1f}"; hr = lambda r: f"({100 * r['linked'][0]:.1f} to {100 * r['linked'][1]:.1f})".replace('-', '−')
    for a in ('BB', 'BR', 'RB', 'RR'): has(' '.join(str(x['right'][a]) for x in (w['188'], w['112 (not planned)'], w['300'], w['320'])), 'wren ' + a)
    for k in ('188', '320', '300'): r = w[k]['(a) reranker as it is minus BM25 as it is']; has(h(r), 'wren a ' + k); has(hr(r), 'wren a ' + k)
    for q in ('(b) order', '(c) which three', '(a) reranker as it is minus BM25 as it is'): has(' '.join('+' + h(w[k][q]) + ' ' + hr(w[k][q]) for k in ('188', '300', '320')), q)
    r = w['112 (not planned)']['(c) which three']; has(f"{-100 * r['diff'] + 1e-9:.1f} of every hundred ({-100 * r['linked'][1]:.1f} to {-100 * r['linked'][0]:.1f}; looked", 'the 112, which abstracts'); x = w['188']['right']; assert (x['RB'] - x['BB'], x['RR'] - x['BR'], x['BR'] - x['BB'], x['RR'] - x['RB']) == (14, 10, 6, 2)
    for k in ('188', '320'):
        v = w[k]['a marked abstract in both threes']; has(f"({v['claims']} such claims)", 'both'); has(f"{100 * v['(c)'][0]:.1f}", 'both'); has(f"({100 * v['(c)'][1]:.1f} to {100 * v['(c)'][2]:.1f})".replace('-', '−'), 'both')
v = o['wren as reranker, K = 20']
for k, x in (('BM25', 'BM25'), ('point by point', 'point'), ('by list', 'list'), ('large', 'large')): has(f"{s3(v['means'][k]['ndcg@10'])} {v['means'][k]['first three']}", 'LLM ' + k)
has(ran(v['minus BM25']['by list']), 'list minus BM25'); has(ran(v['large minus']['point by point']), ''); has(ran(v['large minus']['by list']), ''); has(f"{v['calls, faulty, left out'][1]} of {v['calls, faulty, left out'][0]} calls", '')
x = o['whole library, small']; has(s3(x['ndcg@10']) + f", with a marked abstract in the first three for {x['first three']} claims", 'whole library')
x = o['small on merged minus as it was, the 300 in parts (not planned)']; m3 = lambda v: s3(v).replace('-', '−'); in_ = lambda r: f"{m3(r['linked'][0])} to {m3(r['linked'][1])}"
for k, a in (('the 188', ' ('), ('the 112', ' there ('), ('marked abstract cut at 512', ' ('), ('marked abstract whole', ' (')): r = x[k]; has(sg(r['diff']), 'small in parts ' + k); has(in_(r), 'small in parts ' + k)
assert [x[k]['claims'] for k in x] == [188, 112, 58, 242]; x = o['against the merged list, other K (not planned)']; r = x['300']['small 10']['ndcg@10']; has(sg(r['diff']) + ', ' + in_(r), 'small 10'); r = x['300']['small 20']['ndcg@10']; has(sg(r['diff']), 'small 20'); has(' to '.join(f'{v:.4f}'.replace('-', '−') for v in r['linked']), 'small 20')
r = x['188']['small 100']['hit@3']; has(f"+{100 * r['diff']:.1f} of every hundred, {100 * r['linked'][0]:.1f} to {100 * r['linked'][1]:.1f}", 'small, first three')
for k in x: a, b = x[k]['small 10']['ndcg@10'].get('linked') or x[k]['small 10']['ndcg@10']['plain']; assert a < 0 < b
if 'wren, merged list' in o:
    w = o['wren, merged list']; h = lambda r: f"{100 * r['diff']:+.1f} ({100 * r['linked'][0]:.1f} to {100 * r['linked'][1]:.1f})".replace('-', '−')
    for c in ('as', '10', '100'): has(' '.join(str(w[k]['right'][c]) for k in ('188', '112', '300')), 'wren, merged ' + c)
    r = w['320']['right']; has(f"{r['as']} right answers as it was, {r['10']} with its first 10 reranked, {r['100']}", 'wren, merged, the 320')
    r = w['300']; has(h(r['10 minus as']).replace(' (', ' of every hundred ('), 'wren, merged 10'); has(h(r['100 minus as']), 'wren, merged 100')
    for k in ('300', '320'):
        for q in ('10 minus as', '100 minus as', '100 minus 10'): a, b = w[k][q]['linked']; assert a < 0 < b
    r = w['188']['100 minus as']; has(f"+{100 * r['diff']:.1f} ({100 * r['linked'][0]:.1f} to {100 * r['linked'][1]:.1f}).", 'wren, merged 188'); assert w['188']['10 minus as']['linked'][0] < 0
    r = x['300']['large 10']['ndcg@10']; has(f"{sg(r['diff'])} on all 300 ({in_(r)})", 'the list at 10'); assert x['320']['large 10']['ndcg@10']['linked'][0] > 0
r = v['minus BM25']['point by point']; has(f"{sg(r['diff'])} ({r['linked'][0]:.4f} to {r['linked'][1]:.4f})".replace('(-', '(−'), 'point by point minus BM25'); assert [round(u[f'{m}, K = 10'][0] / 10, 1) for m in ('small', 'large')] == [1.0, 7.8] and [round(u[f'{m}, K = 100'][0] / 100, 1) for m in ('small', 'large')] == [.9, 8.3]
print(n, 'numbers,', bad, 'missing')
