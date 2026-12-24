"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its output; @@ERR f@@ the last line of its error; @@EVAL e@@ the error of expression e, @@EVALM e@@ without its type;
@@WARN e@@ its warning; @@INS row column@@ a count of instructions; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l2.json')); P = D['programs']
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))


def out(n): assert 'error' not in P[n], n; return e(P[n]['out'])
def ev(x, short): s = D['eval'][html.unescape(x)]['error']; return e(s.split(': ', 1)[1] if short else s)
def ins(a): i, j = map(int, a.split()); return f"{D['instructions'][i][j]:,}"


FILL = {'CODE': code, 'OUT': out, 'ERR': lambda n: e(P[n]['error']), 'EVAL': lambda x: ev(x, 0), 'EVALM': lambda x: ev(x, 1), 'WARN': lambda x: e(D['eval'][x]['warning']), 'INS': ins, 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
