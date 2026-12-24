"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@NEW f@@ the same with the lines that are not in one.py marked; @@OUT f@@ what it printed; @@ERR f@@ the last line of its error; @@T@@ the reading time;
@@SPEED i|key|what@@ a number of section 8 from speed.json: what = ms, or a number of windows for windows a second; without the file a visible "open"."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l18.json'))
S = json.load(open(H + '/speed.json')) if os.path.exists(H + '/speed.json') else None
e = lambda s: html.escape(s, quote=False)
src = lambda n: open(f'{H}/code/{n}.py').read().rstrip('\n')
dim = lambda s: re.sub(r'(#.*)$', r'<span class="c">\1</span>', e(s))
code = lambda n: '\n'.join(map(dim, src(n).split('\n')))
bare = lambda s: re.sub(r'\s*#.*', '', s).rstrip()


def new(n):
    old = {bare(x) for x in src('one').split('\n')}
    return '\n'.join(f'<span class="new">{dim(x)}</span>' if bare(x) and bare(x) not in old else dim(x) for x in src(n).split('\n'))


def speed(a):
    i, key, what = a.split('|')
    if not S: return '<span class="dd-open">open</span>'
    ms = S['cases'][int(i)][key]
    return (f'{ms:,.1f}' if ms > 20 else f'{ms:.2f}') if what == 'ms' else f'{int(what) / ms * 1000:,.0f}'


err = lambda n: e(D['programs'][n]['errors'][0])
FILL = {'CODE': code, 'NEW': new, 'OUT': lambda n: e(D['programs'][n]['out']), 'ERR': err, 'SPEED': speed, 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
