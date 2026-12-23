"""Called by build.sh. Without arguments: writes parts/50_js_ti_data.js (the runs that the figures draw) from l9.json. With files: prints them with
@@FILE name@@ (a program of this folder), @@OUT retry@@ (what it printed) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l9.json'))
DRAWN = ['lost', 'repair update', 'repair lock', 'repair level', 'report RC', 'report RR', 'skew RR', 'skew SER']
if len(sys.argv) == 1:
    runs = {k: {'steps': D['runs'][k]['steps'], 'now': [D['runs'][k]['committed before']] + D['runs'][k]['committed after each step']} for k in DRAWN}
    open(H + '/../parts/50_js_ti_data.js', 'w').write('// written by lesson9/build_data.py from lesson9/l9.json (recorded on PostgreSQL 18.7); do not edit by hand\nwindow.TID=' + json.dumps({'runs': runs, 'transaction': D['transaction']}, separators=(',', ':')) + ';\n'); sys.exit()
def code(name):
    s = html.escape(open(f'{H}/{name}').read().rstrip('\n'), quote=False); mark = '--' if name.endswith('.sql') else '#'
    return re.sub(r'(?m)(?<![\w"])(' + mark + r' .*)$', r'<span class="c">\1</span>', s)
for f in sys.argv[1:]:
    s = open(f).read()
    s = re.sub(r'@@FILE (\S+)@@', lambda m: code(m.group(1)), s).replace('@@OUT retry@@', html.escape(D['retry']['printed'].rstrip('\n'), quote=False)).replace('@@T@@', open(H + '/time.txt').read().strip())
    sys.stdout.write(s)
