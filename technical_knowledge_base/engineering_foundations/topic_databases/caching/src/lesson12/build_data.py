"""Called by build.sh. Without arguments: writes parts/50_js_cx_data.js (what the figures draw) from l12.json. With files: prints them with @@FILE name@@ (a program
of this folder), @@OUT cache_aside@@ (what it printed), @@XF name@@ (the 5,000 simulated early refreshes), @@XFDRAW@@ and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l12.json'))
if len(sys.argv) == 1:
    title = lambda v: None if v is None else v if v.startswith('ticket') else json.loads(v)[-1][1]
    runs = {k: [{'r': s['request'], 'a': s['action'], 'v': s['value'], 'x': s['answer'], 'c': title(s['cache']), 'd': s['database']} for s in D['forced'][k]] for k in ('before', 'stale', 'ticket')}
    ev = D['evict']; keep = lambda k: [{x: s[x] for x in ('ask', 'hit', 'out', 'held')} for s in ev[k]['steps']]; w = D['cost']['who asks']
    o = {'runs': runs, 'lru': keep('by hand'), 'LRU': keep('LRU'), 'LFU': keep('LFU'), 'ask': [w['share of 1%'], w['share of 10%'], w['curve']]}
    open(H + '/../parts/50_js_cx_data.js', 'w').write('// written by lesson12/build_data.py from lesson12/l12.json (recorded on PostgreSQL 18.7 and Redis 8.12.2); do not edit by hand\nwindow.CXD=' + json.dumps(o, separators=(',', ':')) + ';\n'); sys.exit()
def code(name):
    s = html.escape(open(f'{H}/{name}').read().strip('\n'), quote=False)
    return re.sub(r'(?m)(?<![\w"])(# .*)$', r'<span class="c">\1</span>', s)
X = D['xfetch']; XF = {k: str(v) for k, v in X.items()} | {'exactly one': str(round(X['exactly one'] * 100)), 'mean': f"{X['mean']:.1f}"}
for f in sys.argv[1:]:
    s = open(f).read()
    s = re.sub(r'@@FILE (\S+)@@', lambda m: code(m.group(1)), s).replace('@@OUT cache_aside@@', html.escape(D['programs']['cache_aside'].rstrip('\n'), quote=False)).replace('@@T@@', open(H + '/time.txt').read().strip())
    sys.stdout.write(re.sub(r'@@XF ([\w ]+)@@', lambda m: XF[m.group(1)], s).replace('@@XFDRAW@@', str(D['xfetch']['the draw on the page'])))
