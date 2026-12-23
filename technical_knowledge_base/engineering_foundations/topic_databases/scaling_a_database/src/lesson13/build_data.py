"""Called by build.sh. Without arguments: writes parts/50_js_sl_data.js (what the figures draw) from l13.json. With files: prints them with @@FILE name@@ (a script of
this folder) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l13.json'))
if len(sys.argv) == 1:
    M, K = D['months'], D['keys']; d = {'months': [[k[9:].replace('_', '-'), v] for k, v in M['pages'].items()], 'keys': {k: K[k] for k in ('user', 'chat', 'month')}, 'week': K['week'], 'moved': K['groups moved'], 'after': K['48 groups, after']}
    open(H + '/../parts/50_js_sl_data.js', 'w').write('// written by lesson13/build_data.py from lesson13/l13.json; do not edit by hand\nwindow.SLD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
def code(n): return re.sub(r'(?m)((?:--|#) .*)$', r'<span class="c">\1</span>', html.escape(open(f'{H}/{n}').read().rstrip('\n'), quote=False))
for f in sys.argv[1:]: sys.stdout.write(re.sub(r'@@FILE (\S+)@@', lambda m: code(m.group(1)), open(f).read()).replace('@@T@@', open(H + '/time.txt').read().strip()))
