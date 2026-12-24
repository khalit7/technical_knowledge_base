"""Run by build.sh. Without arguments: writes parts/50_tq_data.js (what the figures need of runs/out/*.json).
With "code": copies stdin to stdout and fills the slots: the whole prompt of section 3 (runs/out/prompt.txt) and the reading times."""
import html, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); o = json.load(open(f'{H}/runs/out/results.json'))
if sys.argv[1:] == ['code']:
    s = sys.stdin.read(); t = json.load(open(f'{H}/reading_time.json'))
    for a, x in (('@@PROMPT@@', html.escape(open(f'{H}/runs/out/prompt.txt').read().strip('\n'), quote=False)), ('@@READ@@', t['read']), ('@@ADV@@', t['adv'])): s = s.replace(a, x)
    sys.stdout.write(s); sys.exit()
T = o['tables']; d = {'records': {k: o['records'][k] for k in ('relevant', 'first50')}, 'answers': {'10': o['wren']['top10']['story'], '50': o['wren']['top50']['story']}}
d['told'] = {k: o['told'][k]['right'] for k in ('schema', 'values', 'note', 'both')}
d['tables'] = {k: {'there': T[a].get('all_there', 498), 'right': T[a]['right'], 'tokens': T[a]['tokens'], 'right_there': T[a].get('right_there', T[a]['right'])} for k, a in (('3', 'top3'), ('5', 'top5'), ('10', 'top10'), ('20', 'top20'), ('75', 'all'))}
r = o['ran, of both']; b = o['told']['both']; d['ran'] = {'refused': b['error'], 'norows': b['empty'], 'null': r['null'], 'right': r['right'], 'wrong': 498 - b['error'] - b['empty'] - r['null'] - r['right']}
d['small'] = {f: {k: [o['small tables'][f'{f} {k}'][n]['right'] for n in ('5', '10', '20', '40', '80', '160')] for k in ('look', 'count')} for f in ('markdown', 'html')}
c = o['cancer']; d['cancer'] = [[i, i in c['like'], i in c['wren']] for i in c['hand']]
cl = {q[0]: q[1] for q in json.load(open(f'{H}/runs/out/cancer_claims.json'))}; d['claims'] = {i: cl[i] for i in c['hand']}
open(f'{H}/parts/50_tq_data.js', 'w').write('// written by src/build_data.py from src/runs/out/results.json; do not edit by hand\nwindow.TQD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
