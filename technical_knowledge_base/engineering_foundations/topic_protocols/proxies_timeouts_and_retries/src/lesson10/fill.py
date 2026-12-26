"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_pr_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
AFTER = " -w '\\nstatus %{http_code} after %{time_total} s\\n'"
HIDE = ('Date:', 'Content-Length:', 'Connection:', 'alt-svc:')
rnd = lambda t: re.sub(r'(status \d+ after )(\d+\.\d+) s', lambda m: f'{m[1]}{float(m[2]):.{2 if float(m[2]) < 1 else 1}f} s', t)
def cmd(o):
    c = o['cmd'].replace(AFTER, ''); t = o['out'].rstrip()
    t = '\n'.join(l for l in t.split('\n') if not l.startswith(HIDE)); t = re.sub(r'\n+(status \d)', r'\n\1', t); t = rnd(t); return f'laptop$ {c}\n{t}'
def words(o): return max(int(a or b) for a, b in re.findall(r'model has written (\d+) words|Words written: (\d+)', '\n'.join(l for _, l in o['programs'])))
J, C, S = D['job'], D['careful'], D['speakers']
def short(o):                                                    # a long streamed answer: its first and last lines, the cut said
    L = [l for l in cmd(o).split('\n') if l]; return '\n'.join(L[:4] + ['...  (86 more words, one each second)'] + L[-4:])
def ssf(o):
    L = o['out'].split('\n'); return 'front$ ss -tn\nState  Local Address:Port   Peer Address:Port\n' + '\n'.join(f'{a[0]:<7}{a[3]:<21}{a[4]}' for a in sorted((l.split() for l in L[1:] if l.strip()), key=lambda a: a[3], reverse=True))
three = D['three_times']; three = three.get('asked', three)
hand, asks = J['hand_in'], J['asks']; done = next(i for i, a in enumerate(asks) if 'answer' in a['out'] or 'done' in a['out'])
def plain(o): return rnd(re.sub(r'\n+', '\n', '\n'.join(l for l in o['out'].strip().split('\n') if not l.startswith(HIDE))))
PZ = D['puzzle'].get('asked', D['puzzle'])
OUT = {
    'puzzle': f"laptop$ {PZ['cmd']}\n" + re.sub(r'\n+(status)', r'\n\1', PZ['out'].rstrip()),
    'ss': ssf(D['two']['ss']), 'off': cmd(S['off']) if 'off' in S else '', 'model fails': cmd(S[next(k for k in S if 'model' in k)]),
    'drip 4': cmd(D['clocks']['drip 4']), 'stream': short(D['words']['stream']),
    '429': cmd(D['patient']['later']), 'patient': 'laptop$ python patient.py\n' + D['patient']['away 4']['out'].rstrip(),
    'three': 'laptop$ python as_library.py 600\n' + three['out'].rstrip(),
}
nine = D['nine'].get('asked', D['nine']); nl = [t for t, l in nine['programs'] if 'bug' in l]; assert len(nl) == 9
OUT['nine'] = '\n'.join(f'{t - nl[0]:6.1f} s  app has a bug' for t in nl)
OUT['job'] = '\n'.join([f"laptop$ {hand['cmd'].replace(AFTER, '')}", plain(hand), '', f"laptop$ {asks[0]['cmd'].replace(AFTER, '')}      (after 10 s)", plain(asks[0]), f'...  ({done - 1} more questions, each time still working)', f"laptop$ {asks[done]['cmd'].replace(AFTER, '')}      (after {asks[done]['at']:.0f} s)", plain(asks[done])[:110] + ' ...'])
W = D['crowd']; lab = {'exact': 'exactly 1, 2, 4, 8 s', 'full': 'by chance, from 0 up to 1, 2, 4, 8 s'}
rng = lambda v, f: f(min(v)) if f(min(v)) == f(max(v)) else f'{f(min(v))} to {f(max(v))}'
ctab = '\n'.join(f'<tr{" class=on" if k == "full" else ""}><td>{lab[k]}</td><td class="n">{rng([r["served"] for r in W[k]], str)}</td><td class="n">{rng([r["questions"] for r in W[k]], str)}</td><td class="n">{rng([r["last"] for r in W[k]], lambda x: f"{x:.1f}")} s</td></tr>' for k in ('exact', 'full'))
NM = {'exact': 'exactly w', 'full': 'by chance from 0 to w (this lesson)', 'half': 'by chance from half of w to w', 'library': 'by chance from three quarters of w to w'}
stab = '\n'.join(f'<tr><td>{NM[k]}</td><td class="n">{rng([r["served"] for r in W[k]], str)}</td><td class="n">{rng([r["questions"] for r in W[k]], str)}</td><td class="n">{rng([r["last"] for r in W[k]], lambda x: f"{x:.1f}")} s</td></tr>' for k in NM)
w60, w30 = words(C['proxy']), words(C['program 30'])
B = D.get('box', [])
def rule(c):                                                     # the live box's rule, the same as in 52_js_pr_box.js: who, when, what the program sees
    P, F, A, T, L, how = (c[k] for k in ('program', 'front', 'app', 'think', 'write', 'send')); E = T + L; ev = []
    quiet = {'whole': E, 'words': T, 'signs': 15}[how]
    if A < T: ev.append((A, 'app')); quiet = min(quiet, A) if how != 'signs' else 15
    if P < quiet: ev.append((P, 'program'))
    if F < quiet: ev.append((F, 'front'))
    return min(ev) if ev else (E, None)
def seen(c):
    if c['end'] == 'my limit': return 'program'
    if c['done']: return None
    if c['html'] and c['status'] == 504: return 'front'
    if c['error'] or c['json']: return 'app'
    return 'front' if c['status'] == 200 else '?'
bad = [(c, rule(c), seen(c)) for c in B if rule(c)[1] != seen(c) or abs(rule(c)[0] - c['s']) > 3]
short_run = next(o['out'] for k, o in D['patient'].items() if k.startswith('away') and 'gave up after 5' in o['out']); assert sum('gave up' in o['out'] for k, o in D['patient'].items() if k.startswith('away')) == 1
waited = f"{sum(map(float, re.findall(r'again in ([0-9.]+) s', short_run))):.1f}"
sec = lambda o: f"{float(re.search(r'status [0-9]+ after ([0-9.]+) s', o['out'])[1]):.1f}"
CS = D['case']; nid = re.search(r'msg_([0-9]+)', D['twice']['after']['out'])[1]
V = {'stops s': sec(CS['stops']), 'stops 300 s': sec(CS['stops, app 300']), 'healthy s': sec(CS['healthy']), 'next id': nid, 'short run': waited, 'spread table': stab, 'crowd table': ctab, 'careful 60': str(w60), 'waste 60': str(w60 - 60), 'careful 30': str(w30), 'waste 30': str(w30 - 30), 'signs s': re.search(r'after (\d+)', D['words']['signs']['out'])[1], 'box same': f'{len(B) - len(bad):,}'}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('patient.py', 'nine.py')}
if __name__ == '__main__':
  if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): t = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], t)
        sys.stdout.write(t)
  else:
    if bad: print('BOX: rule and world differ in', len(bad), 'settings, e.g.', bad[:3])
    def bins(r):
        n = {}
        for t, s in r['out']: k = int((t - .08) / .25); n.setdefault(k, [0, 0]); n[k][0 if s == 200 else 1] += 1
        return [[k, *v] for k, v in sorted(n.items())]
    data = dict(crowd={k: bins(W[k][0]) for k in ('exact', 'full')}, nine=[round(t - nl[0], 1) for t in nl], careful=[w60, w30])
    open(H + '/../parts/40_js_pr_data.js', 'w').write('// written by src/lesson10/fill.py from the recorded runs; do not edit by hand\nwindow.PRD=' + json.dumps(data, separators=(',', ':')) + ';\n')
