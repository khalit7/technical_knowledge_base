"""Called by build.sh. Without arguments: writes parts/50_js_rv_data.js (what the figures draw) from l10.json. With files: prints them with @@FILE name@@ (a script of
this folder), @@OUT ...@@ (recorded output) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l10.json')); W = D['autovacuum']['held']
if len(sys.argv) == 1:
    NM = {1: 'Emma', 2: 'Karim', 3: 'Lucia', 4: 'Oskar'}
    def nxt(s, l): return next((m['line'] for m in s['lines'] if m['kind'] == 'version' and l['next'] == f"(0,{m['line']})" and m is not l and m['made by'] == l['ended by']), 0)   # the next version of the chain, if it is still there
    def pg(s): return {'free': s['free bytes'], 'entries': [[l['line'], {'version': 1, 'points to': 2, 'free': 0}[l['kind']], l.get('to', 0)] for l in s['lines']], 'v': [[l['line'], NM[l['user']], l['balance'], l['made by'], l['ended by'], nxt(s, l)] for l in sorted((l for l in s['lines'] if l['kind'] == 'version'), key=lambda l: l['at byte'])]}
    V = {s['what']: pg(s) for s in D['versions']}; G = D['growth']
    d = {'pages': [V[k] for k in ('start', 'charge 50, open', 'charge 50, committed', 'charge 30, committed', 'charge 10, rolled back', 'after VACUUM', 'gift of 5, committed')], 'wait': D['two']['wait']['steps'], 'grow': {k: G[k]['points'] for k in ('nobody', 'held')}}
    open(H + '/../parts/50_js_rv_data.js', 'w').write('// written by lesson10/build_data.py from lesson10/l10.json (recorded on PostgreSQL 18.7); do not edit by hand\nwindow.RVD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
e = lambda s: html.escape(s, quote=False)
def code(n): return re.sub(r'(?m)(--.*)$', r'<span class="c">\1</span>', e(open(f'{H}/{n}').read().rstrip('\n')))
OUT = {'who waits': D['who waits']['psql'], 'log line': D['growth']['held']['log line'], 'dead.sql': W['dead.sql'], 'oldest.sql': W['oldest.sql']}
held, writer = [[c.strip() for c in l.split('|')] for l in W['oldest.sql'].split('\n')[2:4]]; assert held[1] == 'eval_run' and writer[1] == 'checkout'
for f in sys.argv[1:]:
    s = open(f).read(); s = re.sub(r'@@FILE (\S+)@@', lambda m: code(m.group(1)), s); s = re.sub(r'@@OUT ([^@]+)@@', lambda m: re.sub(r'(?m)^(.*eval_run.*)$', r'<mark style="background:var(--hl);color:inherit">\1</mark>', e(OUT[m.group(1)].strip('\n'))), s)
    s = s.replace('@@XMIN@@', held[4]).replace('@@XID@@', writer[3]).replace('@@IXD@@', str(D['usage']['a counter row with an index on tokens']['dead, VACUUM finds'])).replace('@@DP@@', f"{D['usage']['a counter row with an index on tokens']['dead line pointers before VACUUM']:,}").replace('@@T@@', open(H + '/time.txt').read().strip()); sys.stdout.write(s)
