"""Run by build.sh. Without arguments: writes parts/50_js_hy_data.js (what the lesson's figures need of runs/*.json).
With "code": copies stdin to stdout, fills the lesson's slots (the code of runs/fuse.py and its output, wren's answers, the table of comparisons, the reading times) and the Advanced tab's @@key@@ from facts.json."""
import contextlib, html, io, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(f'{H}/{f}')); o, x, f = J('runs/out.json'), J('runs/extras.json'), J('runs/figdata.json')
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/fuse.py').read(); a, b = src.split('def stretch(scores):')
    demo = open(f'{H}/runs/demo.py').read().split('# --- one\n')[1].split('# --- two\n')[0].strip('\n')
    run = io.StringIO()
    with contextlib.redirect_stdout(run): exec(a + demo, {})
    show = lambda t: re.sub(r'(#.*)$', r'<span class="c">\1</span>', html.escape(t.strip('\n'), quote=False), flags=re.M)
    sg = lambda v, d=3: ('+' if v > 0 else '−' if v < 0 else '') + f'{abs(v):.{d}f}'; nm = {'minilm': 'MiniLM', 'bge': 'bge-small', 'qwen3': 'Qwen3-Embedding'}
    def cell(s, k): p = o['paired'][s][k]['ndcg@10']; m = lambda v: f'{v:.3f}'.replace('-', '−'); return f"{sg(p['diff'])} ({m(p['linked'][0])} to {m(p['linked'][1])})"
    rows = [(f'RRF with {nm[n]}, minus BM25', f'rrf-{n} minus bm25', 1) for n in nm] + [(f'RRF with {nm[n]}, minus {nm[n]}', f'rrf-{n} minus {n}', 1) for n in nm] + [(f'weighted minus RRF, {nm[n]}', f'w-{n} minus rrf-{n}', 0) for n in nm] + [(f'weighted with {nm[n]}, minus BM25', f'w-{n} minus bm25', 0) for n in nm] + [(f'weighted with {nm[n]}, minus {nm[n]}', f'w-{n} minus {n}', 0) for n in nm]
    pairs = '\n'.join(f'<tr><td>{t}</td><td class="n">{cell("188", k)}</td><td class="n">{cell("320", k) if both else "tuned there"}</td></tr>' for t, k, both in rows)
    # Bruch, Gai and Ingber, arXiv 2210.11934v2, Table 2: words, meaning, weighted, RRF
    BT = {'MS MARCO': (.309, .441, .454, .425), 'Natural Questions': (.382, .505, .542, .514), 'Quora': (.800, .889, .901, .877), 'NFCorpus': (.268, .296, .327, .312), 'HotpotQA': (.682, .520, .699, .675), 'FEVER': (.689, .558, .744, .721), 'SciFact': (.698, .681, .753, .730), 'DBPedia': (.415, .425, .512, .489), 'FiQA': (.315, .467, .496, .464)}
    bruch = '\n'.join(f'<tr><td>{k}</td>' + ''.join(f'<td class="n">{v:.3f}</td>' for v in (w, m, r, c)) + '</tr>' for k, (w, m, c, r) in BT.items())
    # section 6's grid: RRF minus one search alone; "better" where both ranges (plain and linked) leave out 0
    def verdict(n, a):
        sure = [k for k in ('188', '320') if (p := o['paired'][k][f'rrf-{n} minus {a}']['ndcg@10'])['linked'][0] > 0 and p['plain'][0] > 0]; assert all(o['paired'][k][f'rrf-{n} minus {a}']['ndcg@10']['linked'][1] > 0 for k in ('188', '320'))
        return 'better on both sets' if len(sure) == 2 else f'better on the {sure[0]} only' if sure else 'cannot tell'
    nd = lambda s, n: o['means'][s][n]['ndcg@10']; best = {n: max(('bm25', n), key=lambda x: nd('188', x)) for n in nm}; assert all(max(('bm25', n), key=lambda x: nd('320', x)) == best[n] for n in nm)   # the stronger one on both sets
    one = lambda n, x: (lambda t: f'<b>{t}</b>' if best[n] == x else t)(f"{ {'bm25': 'BM25', 'qwen3': 'Qwen3'}.get(x, nm.get(x))} {nd('188', x):.3f}")
    rows6 = [('each alone, on the 188', lambda n: one(n, 'bm25') + '<br>' + one(n, n)), ('RRF against the weaker one', lambda n: verdict(n, n if best[n] == 'bm25' else 'bm25')), ('RRF against the stronger one', lambda n: verdict(n, best[n]))]
    grid = '<div class="tw"><table class="hy-t"><thead><tr><th></th>' + ''.join(f'<th>BM25 with {v}</th>' for v in nm.values()) + '</tr></thead><tbody>\n' + '\n'.join(f'<tr><td>{t}</td>' + ''.join(f'<td>{c(n)}</td>' for n in nm) + '</tr>' for t, c in rows6) + '\n</tbody></table></div>'
    t = J('reading_time.json'); F = J('facts.json') | {'CODE1': show(a + demo), 'OUT1': html.escape(run.getvalue().strip(), quote=False), 'CODE2': show('def stretch(scores):' + b), 'PAIRS': pairs, 'BRUCH': bruch, 'GRID': grid, 'WREN': open(f'{H}/wren.html').read().strip(), 'WRENSUM': open(f'{H}/wren_summary.html').read().strip(), 'READ': t['read'], 'ADV': t['adv']}
    fill = lambda s: re.sub(r'@@(\w+)@@', lambda m: F.get(m[1], m[0]), s); sys.stdout.write(fill(sys.stdin.read())); sys.exit()
M = o['means']; r = J('runs/review.json')['merge first, then reorder']; W = o['weight']['minilm']; T = x['tiny']['birth-weight']
d = {'tiny': {'words': list(T['bm25']), 'meaning': list(T['minilm']), 'sum': list(T['rrf'].items())},
     'raw': [['1', 'BM25\'s first', *[f['Bcl2']['first three by the raw sum'][0][k] for k in ('bm25 score', 'cosine')]], ['2', 'BM25\'s second', *[f['Bcl2']['first three by the raw sum'][1][k] for k in ('bm25 score', 'cosine')]], ['3', 'BM25\'s third', *[f['Bcl2']['first three by the raw sum'][2][k] for k in ('bm25 score', 'cosine')]], [str(f['Bcl2']['place of the marked one by the raw sum']), 'the marked one', round(x['Bcl2']['bm25 score'], 2), round(x['Bcl2']['cosine'], 3)]],
     'k': {c: [[r['title'], r['marked'], r['bm25'], r['minilm']] for r in f[c]['rows']] for c in f}, 'place': {c: x[c]['place by weight'] for c in ('CTCF', 'Bcl2')},
     'curve': W['nDCG@10 on the 320 by w'], 'settle': {n: v['w'] for n, v in W['settling'].items()},
     'ndcg': {n: [M['188'][k]['ndcg@10'] for k in (n, 'rrf-' + n, 'w-' + n)] for n in ('minilm', 'bge', 'qwen3')}, 'bm25': M['188']['bm25']['ndcg@10'],
     'hurt': [['A finished list, nDCG@10', 3, [[t, r['nDCG@10, the 188'][k], c] for t, k, c in (('merged, then reordered', 'merge, then reorder', 0), ('reordered, then merged', 'reorder, then merge', 1), ('reordered, not merged', 'reorder only', 0))]], ['A clearly weaker partner, first three, of every hundred', 0, [[t, round(M['188'][k]['hit@3'] * 100), c] for t, k, c in (('BM25 alone', 'bm25', 0), ('merged by RRF', 'rrf-no network', 1), ('the poor search alone', 'no network', 2))]]]}
open(f'{H}/parts/50_js_hy_data.js', 'w').write('// written by src/build_lesson.py from src/runs/*.json; do not edit by hand\nwindow.HYD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
