"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT p@@ its output; @@ERR p@@ the last line of its error; @@WARN p@@ the first two sentences of its warning; @@SAY e@@ an error message without its type;
@@KEPT@@, @@SIZES@@ table rows; @@V name@@ one number; @@JSON key@@ recorded data for a figure; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l3.json')); P = D['programs']
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
row = lambda *c: '<tr>' + ''.join(f'<td class="n">{v}</td>' for v in c) + '</tr>'
def say(n):
    r = D['gradcheck']['own'] if n == 'own gradcheck' else D['say'][n]; assert 'Error: ' in r['result'], r; return e(r['result'].split(': ', 1)[1].rstrip(','))
def value(n): return f"{ {'clear200': D['kept']['cleared from step 200 on, loss at step 299'], 'right50': D['50 steps of 4, last loss']['right'], 'own50': D['50 steps of 4, last loss']['own']}[n]:.4f}"
sizes = lambda: ''.join(f'<tr><td class="n">{s}</td><td class="n">{n:,}</td><td>' + ', '.join(f'{v:.2f}' for v in a) + '</td><td>' + ', '.join(f'{v:.2f}' for v in b) + '</td></tr>' for s, n, a, b in D['sizes'])
FILL = {'CODE': code, 'OUT': lambda n: e(P[n]['out']), 'ERR': lambda n: e(P[n]['error']), 'WARN': lambda n: e('. '.join(P[n]['warning'].split('. ')[:2]) + '.'), 'SAY': say, 'V': value, 'SIZES': lambda _: sizes(),
        'KEPT': lambda _: ''.join(row(k, f'{a:.2f}', f'{b:.2f}') for k, (a, b) in D['kept']['sum of sizes, [new, stored]'].items()),
        'JSON': lambda k: json.dumps(D[k], separators=(',', ':')), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
