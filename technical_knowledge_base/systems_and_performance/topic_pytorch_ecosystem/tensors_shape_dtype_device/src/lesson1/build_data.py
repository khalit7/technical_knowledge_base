"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its output on the CPU, @@GOUT f@@ on the GPU; @@ERR 0..2, gpu, gpu5@@ what the runs of the puzzle printed;
@@EVAL e@@ the error of expression e, @@EVALM e@@ without its type; @@GEVAL e@@, @@GEVALM e@@ the same on the GPU; @@RAND cpu|cuda@@; @@PROMOTE@@, @@FINFO@@; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l1.json')); G = json.load(open(H + '/gpu.json'))
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))


def ran(r): assert 'error' not in r, r; return e(r['out'])
def err(n):
    r = G['run 4'] if n == 'gpu' else G['run 5'] if n == 'gpu5' else D['runs'][int(n)]
    return e(r.get('error') or r['out'])
def ev(d, x, short): s = d['eval'][x]['error']; return e(s.split(': ', 1)[1] if short else s)
def promote():
    P = D['promote']; ab = dict(zip(P['names'], ['bool', 'u8', 'i8', 'i16', 'i32', 'i64', 'f16', 'bf16', 'f32', 'f64', 'c64', 'c128']))
    return '<table class="ts-t ts-pg"><thead><tr><th></th>' + ''.join(f'<th>{ab[n]}</th>' for n in P['names']) + '</tr></thead><tbody>' + ''.join(f'<tr><th>{ab[a]}</th>' + ''.join(f'<td>{ab[v]}</td>' for v in r) + '</tr>' for a, r in zip(P['names'], P['grid'])) + '</tbody></table>'
def finfo():
    return ''.join(f"<tr><td>{n}</td><td class=\"n\">{D['bytes'][n]}</td><td class=\"n\">{f['eps']:.4g}</td><td class=\"n\">{f['max']:.5g}</td><td class=\"n\">{f['smallest_normal']:.4g}</td></tr>" for n, f in D['finfo'].items())


FILL = {'CODE': code, 'OUT': lambda n: ran(D['programs'][n]), 'GOUT': lambda n: ran(G['programs'][n]), 'ERR': err, 'EVAL': lambda x: ev(D, x, 0), 'EVALM': lambda x: ev(D, x, 1), 'GEVAL': lambda x: ev(G, x, 0), 'GEVALM': lambda x: ev(G, x, 1),
        'RAND': lambda d: ', '.join(f'{v:.4f}'.replace('-', '−') for v in G['randn'][d]), 'PROMOTE': lambda _: promote(), 'FINFO': lambda _: finfo(), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
