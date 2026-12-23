"""Without arguments: writes ../parts/50_js_cs_data.js (window.CSD, what the lesson's figures draw) from l14.json. With files (called by build.sh): prints them with
@@OUT part|key@@ replaced by the recorded output, @@SRC name@@ by code_<name>.py as it was run, and @@T@@ by the reading time in time.txt."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l14.json'))
if len(sys.argv) == 1:
    names = list(D['columns']); J = {'names': names, 'cols': [[n, c['plain'], c['encoded'], c['compressed']] for n, c in D['columns'].items()], 'time': [[g['from'], g['to']] for g in D['groups']], 'mix': D['order']['ranges shuffled'],
         'table': D['pg']['table']['bytes'], 'read': {'sum': D['puzzle']['bytes'], 'day': D['day']['bytes'], 'id': D['by id']['bytes'], 'all': D['star'][0]}}
    open(H + '/../parts/50_js_cs_data.js', 'w').write('// written by src/lesson14/build_data.py from l14.json (DuckDB 2.0.1, PostgreSQL 18.7)\nwindow.CSD=' + json.dumps(J, separators=(',', ':')) + ';\n'); sys.exit()
def get(k):
    v = D
    for x in k.split('|'): v = v[x]
    return html.escape(v, quote=False)
src = lambda m: re.sub(r'(?m)((?:^| +)# [^\n]*)', r'<span class="c">\1</span>', html.escape(open(f'{H}/code_{m[1]}.py').read().rstrip(), quote=False))
for f in sys.argv[1:]:
    s = re.sub(r'@@OUT (.*?)@@', lambda m: get(m[1]), open(f).read()); s = re.sub(r'@@SRC (.*?)@@', src, s); sys.stdout.write(s.replace('@@T@@', open(H + '/time.txt').read().strip()))
