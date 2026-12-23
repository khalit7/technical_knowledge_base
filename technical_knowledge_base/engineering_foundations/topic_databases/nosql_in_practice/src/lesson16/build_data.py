"""Called by build.sh. Without arguments: writes parts/56_js_ns_data.js (what the figures draw) from l16.json. With files: prints them with @@FILE name@@ (a program of
this folder), @@OUT chat_doc@@, @@OUT redis@@, @@CQL key@@ (recorded answers) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l16.json')); esc = lambda s: html.escape(s.rstrip('\n'), quote=False)
if len(sys.argv) == 1:
    d = {'table': D['pg']['no index']['pages'], 'pages': D['hand']['pages of the chat'], 'last': D['hand']['pages of the latest 50']}
    open(H + '/../parts/56_js_ns_data.js', 'w').write('// written by lesson16/build_data.py from lesson16/l16.json; do not edit by hand\nwindow.NSD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
def cql(key):
    R = D['cass']['hand'][key]; cols = ['id', 'body'] if len(R[0]) == 2 else ['id', 'chat_id', 'body']; W = [max(len(str(x)) for x in [c] + [r[i] for r in R]) for i, c in enumerate(cols)]
    line = lambda r: ' | '.join(str(x).ljust(w) if isinstance(x, str) else str(x).rjust(w) for x, w in zip(r, W)).rstrip()
    return esc('\n'.join([line(cols), '-+-'.join('-' * w for w in W)] + [line(r) for r in R]))
def code(name): return re.sub(r'(?m)(?<![\w"])(# .*)$', r'<span class="c">\1</span>', esc(open(f'{H}/{name}').read()))
redis = '\n'.join(f'&gt; {esc(a)}\n{esc(b)}' for a, b in D['hand']['list.redis'])
for f in sys.argv[1:]:
    s = re.sub(r'@@FILE (\S+)@@', lambda m: code(m.group(1)), open(f).read()); s = re.sub(r'@@CQL ([^@]+)@@', lambda m: cql(m.group(1)), s)
    sys.stdout.write(s.replace('@@OUT chat_doc@@', esc(D['hand']['chat_doc'])).replace('@@OUT redis@@', redis).replace('@@T@@', open(H + '/time.txt').read().strip()))
