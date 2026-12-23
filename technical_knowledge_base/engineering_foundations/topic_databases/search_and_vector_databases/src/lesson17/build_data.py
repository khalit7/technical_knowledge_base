"""Writes ../parts/50_js_sw_data.js (window.SWD, what the lesson's figures draw) from l17.json; and, called by build.sh with files, prints them with @@OUT part|key@@ replaced by the recorded text,
@@PLAN part|key@@ by a recorded plan without prices, estimates and its lines about planning, @@FILE name@@ by the script as it was run, and @@T@@ by the reading time in time.txt. PostgreSQL's own operator is written with entities, so that build.sh does not take it for a placeholder."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l17.json')); S = D['small']
if len(sys.argv) == 1:
    M = [[5, 'How do I say good morning and good night in Welsh?'], [7, 'Can I get my money back?'], [8, 'Yes. A refund takes about five days.'], [9, 'The payment page shows error E4012.'], [10, 'Refunds for error E4012 are sent automatically.'], [11, 'What does error E4021 mean?']]
    stems = {i: re.findall(r"'([^']+)'", t) for i, t in S['tsvector all']}; ids = lambda t: [(int(a), float(b)) for a, b in re.findall(r'^\s*(\d+) \|\s*([\d.]+)', t, re.M)]
    J = {'messages': [m + [stems[m[0]]] for m in M], 'words': {k: [i for i, _ in ids(v)] for k, v in S['by words'].items()}, 'distance': {k: ids(v) for k, v in S['distance'].items()},
         'entries': S['entries'], 'pages': [D['big']['ilike pages'], D['big']['words count']['pages']], 'recall': [[int(k), v['pages'], v['recall']] for k, v in D['passages']['builds'][2]['ef'].items()], 'exact': D['passages']['exact']['pages'][0], 'walk': D['walk']['small'], 'emma': D['places']['places of the ten nearest, by user']['1']}
    open(H + '/../parts/50_js_sw_data.js', 'w').write('// written by src/lesson17/build_data.py from l17.json (PostgreSQL 18.7, pgvector 1.0.0)\nwindow.SWD=' + json.dumps(J, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/') + ';\n'); sys.exit()


def get(k):
    v = D
    for x in k.split('|'): v = v[x]
    return v


esc = lambda t: html.escape(t, quote=False).replace('@@', '&#64;&#64;')
plan = lambda t: '\n'.join(re.sub(r'  \(cost=\S+ rows=\d+ width=\d+\) \(actual rows=(\S+) loops=\d+\)', r'  (actual rows=\1)', l) for l in t.split('\nPlanning')[0].split('\n') if not re.match(r'\s*Index Searches', l))
HY = open(H + '/hybrid.sql').read(); one = re.sub('^  ', '', HY[HY.index('  SELECT id, ROW'):HY.index('), nearest')], flags=re.M)    # steps.py runs the same pieces
two = 'WITH ' + HY[HY.index('nearest AS'):HY.index('SELECT id,              --')] + 'SELECT * FROM by_meaning ORDER BY place;'
step = lambda n: '\n'.join(re.sub(r'\s+-- step \d', '', l) for l in (one.rstrip() + ';', two, HY[HY.index('SELECT id,              --'):].rstrip())[n - 1].split('\n') if '$3' not in l)
for f in sys.argv[1:]:
    s = open(f).read(); s = re.sub(r'@@OUT (.*?)@@', lambda m: esc(get(m.group(1))), s); s = re.sub(r'@@PLAN (.*?)@@', lambda m: esc(plan(get(m.group(1)))), s)
    s = re.sub(r'@@STEP (\d)@@', lambda m: esc(step(int(m.group(1)))), s)
    s = re.sub(r'@@FILE (.*?)@@', lambda m: esc(open(f'{H}/{m.group(1)}').read().rstrip()), s); sys.stdout.write(s.replace('@@T@@', open(H + '/time.txt').read().strip()))
