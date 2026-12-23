"""Called by build.sh. Without arguments: writes parts/50_js_lt_data.js (what the figures draw) from l8.json. With files: prints them with @@FILE name@@ (a script of
this folder), @@PART write@@ (its first half), @@OUT try@@ (what try_it.py prints now), the table of the filters (@@F..@@, @@A..@@) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l8.json'))
if len(sys.argv) == 1:
    P, L = D['puzzle'], D['128 MB each']
    T = lambda x: round(x['together'] / 1e6)                                 # bytes for each of the million events
    d = {'places': D['places'], 'bill': [[T(P['PostgreSQL, random ids']['bill']), T(P['RocksDB']['bill'])], [T(L['PostgreSQL, random ids, checkpoints 1']), T(L['RocksDB'])], [T(P['PostgreSQL, ids in order']['bill']), T(D['bill again']['RocksDB, ids in order'])]]}
    open(H + '/../parts/50_js_lt_data.js', 'w').write('// written by lesson8/build_data.py from lesson8/l8.json (recorded on PostgreSQL 18.7 and RocksDB 11.14); do not edit by hand\nwindow.LTD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
e = lambda s: html.escape(s, quote=False)
def code(s): return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(s.rstrip('\n')))
read = lambda n: open(f'{H}/{n}').read()
def write_path():
    s, k = re.subn(r'DELETED = .*\n', '', read('mini_lsm.py').split('def get')[0]); assert k == 1; return code(s)
tried = lambda: e(subprocess.run([sys.executable, '-B', 'try_it.py'], cwd=H, capture_output=True, text=True, check=True).stdout.strip('\n'))
X = {}
for k, r in D['filter'].items():
    b = k.split()[0]; q = r['one event, absent']; X[f'@@F{b}@@'] = f"{q['blocks']:.{1 if b == '0' else 2 if b == '5' else 3}f}"; n = q['filter said maybe, wrongly'] / max(1, q['filters asked in vain']) * 100; X[f'@@A{b}@@'] = f'{n:.1f}' if n > .5 else f'{n:.2f}'
for f in sys.argv[1:]:
    s = open(f).read(); s = re.sub(r'@@FILE (\S+)@@', lambda m: code(read(m.group(1))), s)
    if '@@PART write@@' in s: s = s.replace('@@PART write@@', write_path())
    if '@@OUT try@@' in s: s = s.replace('@@OUT try@@', tried())
    for a, b in X.items(): s = s.replace(a, b)
    sys.stdout.write(s.replace('@@T@@', read('time.txt').strip()))
