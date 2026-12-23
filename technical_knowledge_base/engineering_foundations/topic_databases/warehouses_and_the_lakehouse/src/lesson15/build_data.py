"""Called by build.sh. Without arguments: writes parts/50_js_lh_data.js (what the figures draw) from l15.json. With files: prints them with @@FILE name@@ (a script of
this folder), @@OUT n@@ (what lake_n.py printed, recorded in out_n.txt: the Iceberg library is not needed for a build) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l15.json')); read = lambda n: open(f'{H}/{n}').read()
if len(sys.argv) == 1:
    S = D['small']; row = lambda s: [s['commits'], s['on disk']['data']['bytes'], sum(v['bytes'] for k, v in s['on disk'].items() if k != 'data')]
    d = {'cells': D['prune']['cells'], 'small': [row(S[k]) for k in ('one commit', 'every hour', 'every five minutes', 'every minute')]}
    open(H + '/../parts/50_js_lh_data.js', 'w').write('// written by lesson15/build_data.py from lesson15/l15.json (pyiceberg 0.12.0, DuckDB 2.0.1); do not edit by hand\nwindow.LHD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
e = lambda s: html.escape(s, quote=False)
code = lambda s: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(s.rstrip('\n')))
for f in sys.argv[1:]:
    s = open(f).read(); s = re.sub(r'@@FILE (\S+)@@', lambda m: code(read(m.group(1))), s); s = re.sub(r'@@OUT (\w+)@@', lambda m: e(read(f'out_{m.group(1)}.txt').rstrip('\n')), s)
    sys.stdout.write(s.replace('@@T@@', read('time.txt').strip()))
