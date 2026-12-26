"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_h11_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@CODE file@@ (one of these scripts) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in sorted(os.listdir(H + '/out')) if n.endswith('.json')}
SKIP = ('Server', 'Date', 'Connection', 'alt-svc', 'Content-Type', 'Content-Length')     # the page says so: headers that the lesson leaves out
def cut(s, skip=SKIP): return re.sub(r'<html>.*</html>', '<html> ... </html>', '\n'.join(l for l in s.split('\n') if l.split(':')[0] not in skip).rstrip(), flags=re.S)
def curl(r, skip=SKIP): return f"laptop$ {r['cmd']}\n{cut(r['out'], skip)}".rstrip()
K, T, E, P, N, S, L, C, X, G = (D[k] for k in 'key twice errors pages names slow limit changes description puzzle'.split())
no_answer = lambda r: f"laptop$ {r['cmd']}\n(no answer within 1 second)"; assert K['late']['code'] == 28 and not K['late']['out']
OUT = {
    'puzzle': G['runs'][0]['out'].strip(), 'puzzle log': '\n'.join(G['runs'][0]['app']), 'puzzle balance': curl(G['balance']),
    'preview': N['preview'].strip(), 'job made': curl(N['job']), 'cancel': curl(N['cancel'][0]),
    'key late': no_answer(K['late']), 'key again': curl(K['again']), 'key balance': curl(K['balance']), 'key other': curl(K['other']), 'busy': curl(T['second']), 'buy': D['with_key']['runs'][0][0].strip(), 'buy slow': D['with_key']['slow'][0].strip(),
    'bad': curl(E['bad']), 'good': curl(E['good']), 'type': curl(E['type_']).replace('\\\\"', '\\"'),
    'page 1': curl(P['number'][0]), 'new': curl(P['number'][1]), 'page 2': curl(P['number'][2]), 'mark 1': curl(P['mark'][0]), 'mark 2': curl(P['mark'][2]), 'walk': P['walk'].strip(),
    'direct': curl(S['direct']).replace('\n\nafter', '\nafter'), 'job': S['job'].rstrip(), 'failed': curl(D['failed']['get']),
    'first ok': curl(L['three'][0]), 'refused': curl(L['three'][2]), 'patient': L['patient'].rstrip(),
    'v1 v2': curl(C['versions'][0]) + '\n' + curl(C['versions'][1]), 'check': X['check'].strip(), 'thin': X['thin'].strip(),
}
CODE = {n: open(f'{H}/{n}').read().strip() for n in os.listdir(H) if n.endswith(('.py', '.json'))}
CODE['thin.py, functions'], CODE['thin.py, samples'] = (x.strip() for x in CODE['thin.py'].split('# three answers', 1)); CODE['thin.py, samples'] = '# three answers ' + CODE['thin.py, samples']
if len(sys.argv) > 1:
    esc = lambda s: html.escape(s, quote=False)
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@OUT ([^@]+)@@', lambda m: esc(OUT[m[1]]), t); sys.stdout.write(re.sub(r'@@CODE ([^@]+)@@', lambda m: esc(CODE[m[1]]), t))
else: open(H + '/../parts/40_js_h11_data.js', 'w').write('// written by src/lesson11/fill.py from the recorded runs; do not edit by hand\nwindow.H11D=' + json.dumps(dict(limit=L['patient'], job=S['job']), separators=(',', ':')) + ';\n')
if __name__ == '__main__' and os.environ.get('SHOW'): [print('==', k + '\n' + v) for k, v in OUT.items()]
