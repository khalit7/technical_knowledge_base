"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ what it printed; @@ERR p@@ its error, whole; @@ERRS p@@ the first sentence of it; @@SAY a / b@@ the message D[a][b], first sentence; @@JSON key@@ recorded data for a figure; @@LINES p a b@@ lines a to b of its output; @@CMP place slope@@, @@GAP place@@ compare.json; @@ARM arm loss|size@@ arms.json; @@EARLY rule@@ early.json; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l21.json')); P = D['programs']
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#(?!include).*|//.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
first = lambda s: re.split(r'(?<=[.)]\.) Saved|(?<=\.) Saved| Hint', s)[0].strip()
def say(k):
    a, b = k.split(' / '); return e(first(D[a][b]))
C = json.load(open(H + '/compare.json')); cmp_ = lambda p, s: [r['validation']['600'] for r in C if r['place'] == p and r['slope'] == s]
mean = lambda v: sum(v) / len(v)
def lines(k): n, a, b = k.split(); return e('\n'.join(P[n]['out'].split('\n')[int(a):int(b)]))
ARMS = json.load(open(H + '/arms.json'))
def arm(k): a, q = k.split(); return ' '.join(f"{r[q]:.{2 if q == 'loss' else 1}f}" for r in ARMS if r.get('arm') == a)
EARLY = json.load(open(H + '/early.json'))
FILL = {'ARM': arm, 'REAL': lambda k: e('\n'.join(D['real'][k])), 'EARLY': lambda k: ' '.join(f"{r['loss']:.2f}" for r in EARLY if r.get('rule') == k), 'LINES': lines, 'CMP': lambda k: ' '.join(f'{v:.3f}' for v in cmp_(*k.split())), 'GAP': lambda p: f"{mean(cmp_(p, 'wrong')) - mean(cmp_(p, 'right')):.{3 if p == 'relu' else 2}f}", 'DOTS': lambda _: json.dumps([cmp_(p, s) for p in ('relu', 'norm') for s in ('right', 'wrong')]),
        'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'ERR': lambda n: e(P[n]['error']), 'ERRS': lambda n: e(first(P[n]['error'])), 'SAY': say, 'JSON': lambda k: json.dumps(D[k], separators=(',', ':')),
        'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
