"""Writes ../parts/50_js_qp_data.js (window.QPL, what the lesson's figures and the lab draw) from l5.json; and, called by build.sh with files, prints them with
@@OUT part|key@@ replaced by the recorded text (@@SHORT part|key@@: without prices, widths and the lines about pages, filters and dicts) and @@T@@ by the reading time in time.txt."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l5.json'))
DROP = re.compile(r'^\s*(Buffers|Buckets|Rows Removed|Index Searches|Filter|Index Cond|Hash Cond)')


def steps(text):
    """[depth, name, expected rows, rows that came, loops, pages of this step alone] for every step, in the order of the plan; the Hash step (the dict itself) is left out."""
    L, out = text.split('\n'), []
    for i, l in enumerate(L):
        m = re.match(r'^(\s*)(?:->\s+)?(.*?)  \(cost=\S+ rows=(\d+) width=\d+\) \(actual rows=([\d.]+) loops=(\d+)\)', l)
        if not m: continue
        b = next(x for x in L[i + 1:] if 'Buffers' in x); out.append([len(m.group(1)), m.group(2), int(m.group(3)), float(m.group(4)), int(m.group(5)), sum(int(v) for v in re.findall(r'(?:hit|read)=(\d+)', b.split('temp')[0]))])
    for i, s in enumerate(out):    # own pages = pages - those of the direct children
        kids, j = [], i + 1
        while j < len(out) and out[j][0] > s[0]: kids.append(out[j]); j += 1
        d = min((k[0] for k in kids), default=0); s.append(s[5] - sum(k[5] for k in kids if k[0] == d))
    up, res = [], []    # the steps above the current one, in the full plan
    for s in out:
        while up and up[-1][0] >= s[0]: up.pop()
        if s[1] != 'Hash': res.append([sum(u[1] != 'Hash' for u in up), re.sub(r' using \w+', '', s[1]), s[2], s[3], s[4], s[6]])
        up.append(s)
    return res


if len(sys.argv) == 1:
    S = D['stats']; J = {'one': steps(D['plan']['24 messages']), 'before': steps(D['before']['plan']), 'after': steps(D['after']['plan']), 'cities': [[c, round(f * 1e5), dict(S['cities, true'])[c]] for c, f in S['cities: value, share'][:6]],
         'ny': [S['share of New York'] + dict(S['cities: value, share'])['Los Angeles'], S['share of the United States']], 'hist': S['started_at bounds 0 to 14'][:13],
         'price': [[o['nested loop, from its parts']['chats'], round(round(o['nested loop, from its parts']['price of the chats']) + o['nested loop, from its parts']['chats'] * 1.9546), round(o['hash join']['cost'])] for o in (D['before'], D['after'])], 'curve': [[c, round(p + 23610.95 + (c - 143870) * (23886.74 - 23610.95) / (364500 - 143870))] for c, p in D['curve']['points'] if c < 370000], 'base': D['before']['nested loop, from its parts']['price of the chats'], 'export': '\n'.join(l for l in D['export']['plan'].split('\n') if not re.match(r'\s*(Index Searches|Recheck Cond|Heap Blocks)', l)), 'lab': D['lab']}
    open(H + '/../parts/50_js_qp_data.js', 'w').write('// written by src/lesson5/build_data.py from l5.json (PostgreSQL 18.7)\nwindow.QPL=' + json.dumps(J, separators=(',', ':')).replace('</', '<\\/') + ';\n'); sys.exit()


def get(k):
    v = D
    for x in k.split('|'): v = v[x]
    return v


for f in sys.argv[1:]:
    s = open(f).read(); s = re.sub(r'@@OUT (.*?)@@', lambda m: html.escape(get(m.group(1)), quote=False), s)
    s = re.sub(r'@@SHORT (.*?)@@', lambda m: html.escape('\n'.join(re.sub(r'cost=\S+ | width=\d+', '', l) for l in get(m.group(1)).split('\n') if not DROP.match(l)), quote=False), s); sys.stdout.write(s.replace('@@T@@', open(H + '/time.txt').read().strip()))
