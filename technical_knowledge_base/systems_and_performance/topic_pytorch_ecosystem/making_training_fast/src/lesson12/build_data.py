"""Called by build.sh: prints the given part files with programs, output and numbers filled in from card.json. Something that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its first recorded output; @@DIFF n@@ the repair n of variants.py, old and new lines; @@E expr@@ a Python expression over the records (helpers below); @@T@@ the reading time."""
import html, json, os, re, statistics, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
D = json.load(open(H + '/card.json')) if os.path.exists(H + '/card.json') else {}
from facts import *  # noqa: F401,F403,E402  (helpers over the records, shared with check_numbers.py)
import facts, variants  # noqa: E402
e = lambda s: html.escape(s, quote=False)
def code(n): return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def piece(a):       # @@PIECE job|def report|def step@@: the lines of a program from one text up to another
    n, x, y = a.split('|'); s = open(f'{H}/code/{n}.py').read(); i = s.index(x); return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(s[i:s.index(y, i)].rstrip('\n')))
def diff(n):
    out = []
    for a, b in variants.R[n]:
        s = variants.JOB; i = s.index(a); p = s.rindex('\n', 0, i) + 1 if '\n' in s[:i] else 0; q = i + len(a) if a.endswith('\n') else s.index('\n', i) + 1
        old = s[p:q]; new = old.replace(a, b); O, N = old.rstrip('\n').split('\n'), new.rstrip('\n').split('\n')
        out += [f'<span class="pf-del">- {e(l)}</span>' for l in O if l not in N] + [f'<span class="pf-add">+ {e(l)}</span>' for l in N if l not in O and l.strip()]
    return '\n'.join(out)
FILL = {'CODE': code, 'PIECE': piece, 'OUT': lambda n: e(D['programs'][n][0]), 'DIFF': diff, 'E': lambda x: str(eval(html.unescape(x), {**facts.__dict__})), 'T': lambda _: open(H + '/time.txt').read().strip()}
if sys.argv[1:] == ['--figures']: print('window.PF=' + json.dumps(facts.figures(), separators=(',', ':')) + ';'); sys.exit()
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f, encoding='utf-8').read()))
