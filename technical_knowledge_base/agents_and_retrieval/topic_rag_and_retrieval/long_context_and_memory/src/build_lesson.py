"""Run by build.sh. Without arguments: writes parts/50_js_lm_data.js (what the figures need of out/*.json).
With "code": copies stdin to stdout and fills the slots: table A1, the judge's check, the reading times."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f'{H}/out/{n}.json')); N, K, M, T = L('needle_counts'), L('claim_counts'), L('memory_counts'), L('seconds')
B, C, D = K['B'], K['C'], K['D']; LEN = [0, 1000, 2000, 4000, 8000, 16000, 30000]; f1 = lambda v: f'{v:+.1f}'.replace('-', '−').replace('+0.0', '0.0').replace('−0.0', '0.0'); com = lambda v: f'{v:,}'
rg = lambda d: f'{f1(d["diff"])} ({f1(d["low"])} to {f1(d["high"])})'
def tab(head, rows): return '<div class="tw"><table class="lm-t"><thead><tr>' + ''.join(f'<th{" class=n" if i else ""}>{h}</th>' for i, h in enumerate(head)) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</tbody></table></div>'
def a1():
    o = '<p>All differences are in answers of a hundred, with the 95% range. A range that contains 0: we cannot tell. The comparisons named as main in the plan are in bold. With this many rows, a few ranges miss 0 by luck alone.</p><h3>Sections 2 to 4: the needles, right of 200</h3>'
    F = N['first version, with leave to say unknown']; o += tab(['tokens of other text', 'with its words', 'without', 'first prompt: with', 'its "unknown"', 'without', 'its "unknown"'], [[com(n) if n else 'none', N['right'][f'{n} with'], N['right'][f'{n} without']] + [F[k][f'{n} {h}'] for h in ('with', 'without') for k in ('right', 'unknown')] for n in LEN])
    o += '<p>The first prompt allowed "unknown" as an answer. The second, used in the lesson, asks for one name.</p>'
    o += tab(['place in 30,000 tokens', 'with its words', 'without'], [[p, N['right'][f'{p} with'], N['right'][f'{p} without']] for p in ('first', 'middle', 'last')])
    o += f'<p>With ten look-alikes in 8,000 tokens: {N["right"]["alike with"]} right with its words, {N["right"]["alike without"]} without.</p>'
    name = lambda k: k.replace('with:', 'with its words:').replace('without:', 'without its words:').replace('30000', '30,000').replace('8000', '8,000').replace(' 1000', ' 1,000').replace('look-alikes', 'ten look-alikes added')
    main = lambda k: 'last minus first' not in k; b = lambda k, t: f'<b>{t}</b>' if main(k) else t
    o += tab(['needles', 'difference'], [[b(k, name(k)), rg(v)] for k, v in N['diff'].items()])
    o += '<h3>Section 4: near misses and random passages, right of the 188</h3>' + tab(['abstracts in the prompt', 'near', 'random', 'near minus random', 'near minus the marked alone', 'random minus the marked alone'], [[n, B['right of 188'][f'{n}|near'], B['right of 188'][f'{n}|random'], ('<b>%s</b>' if n == 60 else '%s') % rg(B['near minus random'][str(n)]), rg(B['minus alone'][f'{n}|near']), rg(B['minus alone'][f'{n}|random'])] for n in (10, 30, 60)]) + f'<p>The marked abstracts with evidence alone: {B["right of 188"]["alone"]}.</p>'
    o += '<h3>Section 5: everything against the first three</h3>' + tab(['library', 'tokens: everything', 'search', 'the 188: everything', 'search', 'difference', 'the 112: everything', 'search', 'difference'], [[n, com(C['tokens'][f'{n}|everything']), com(C['tokens'][f'{n}|search'])] + [x for m in ('the 188', 'the 112') for x in (C['right'][m][f'{n}|everything'], C['right'][m][f'{n}|search'], ('<b>%s</b>' if n == 80 else '%s') % rg(C['everything minus search'][m][str(n)]))] for n in (15, 30, 60, 80)])
    o += '<p>All 300 claims, at 80 abstracts: ' + f'{C["right"]["the 300"]["80|everything"]} against {C["right"]["the 300"]["80|search"]}, {rg(C["everything minus search"]["the 300"]["80"])}. Everything, 80 against 15 abstracts, on the 188: {rg(C["everything, 80 minus 15"]["the 188"])}.</p>'
    nm = {'3': 'the first 3', '10': 'the first 10', '30': 'the first 30', '60': 'the first 60', 'route': '3, then 30 after "Unable"'}
    o += '<h3>Section 6: the whole library of 5,183</h3>' + tab(['wren reads', 'tokens', 'the 188', 'against 3', 'the 112', 'against 3', 'the 300'], [[t, com(D['tokens']['the 300'][k])] + [x for m in ('the 188', 'the 112') for x in (D['right'][m][k], (('<b>%s</b>' if k in ('30', '60') and m == 'the 188' else '%s') % rg(D['minus 3'][m][k])) if k != '3' else '')] + [D['right']['the 300'][k]] for k, t in nm.items()])
    o += f'<p>The second reading against 30 for every claim, on the 188: {rg(D["route minus 30"]["the 188"])}.</p>'
    HW = [('nothing', 'nothing'), ('short everything', 'short history: everything'), ('short pieces', '5 rounds found'), ('short summaries', 'all notes'), ('full newest', 'full history: the newest that fit'), ('full pieces', '5 rounds found'), ('full summaries', 'all notes'), ('full pieces, no dates', '5 rounds, by score, no dates'), ('full pieces, rule', '5 rounds, dates and the rule')]; q = M['questions']; S = ('changed', 'said once', 'all', 'changed, asked about now')
    o += '<h3>Section 7: memory</h3>' + tab(['wren reads', 'tokens', f'changed, of {q["changed"]}', f'said once, of {q["said once"]}', f'all, of {q["all"]}', f'changed, asked about now, of {q[S[3]]}'], [[t, com(M['tokens'][h])] + [M['right'][k][h] for k in S] for h, t in HW])
    o += tab(['difference', 'changed', 'said once', 'all'], [[k[5:], *(rg(M['diff'][f'{s}: {k[5:]}']) for s in ('changed', 'said once', 'all'))] for k in M['diff'] if k.startswith('all: ')]) + ''.join(f'<p>{k.replace(": ", ", ")}: {rg(v)}.</p>' for k, v in M['diff'].items() if 'dates' in k or 'rule' in k)
    return o
if sys.argv[1:] == ['code']:
    t = json.load(open(f'{H}/reading_time.json')); F = {'READ': t['read'], 'ADV': t['adv'], 'A1': a1(), 'JUDGE': t['judge']}
    sys.stdout.write(re.sub(r'@@(\w+)@@', lambda m: F.get(m[1], m[0]), sys.stdin.read())); sys.exit()
r = lambda n, h: N['right'][f'{n} {h}']; one = T['on the page']
d = dict(one=one, len=LEN, needle={h: [r(n, h) for n in LEN] for h in ('with', 'without')}, place={f'{p} {h}': r(p, h) for p in ('first', 'middle', 'last') for h in ('with', 'without')}, near=B['right of 188'], alike={h: N['right'][f'alike {h}'] for h in ('with', 'without')},
         gen={'right': D['right']['the 188'], 'tokens': D['tokens']['the 300']}, mem={'right': M['right']['all'], 'tokens': M['tokens']}, fact=L('changed_fact'))
open(f'{H}/parts/50_js_lm_data.js', 'w').write('// written by src/build_lesson.py from src/out/*.json; do not edit by hand\nwindow.LMD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
