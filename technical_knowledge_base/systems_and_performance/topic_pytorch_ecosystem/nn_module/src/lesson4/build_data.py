"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its output; @@ERR f@@ its error, @@ERRM f@@ without the type; @@PRINT kind@@ print(net) of the puzzle; @@STATE@@ names and shapes of its state_dict;
@@EMPTY@@, @@LISTNET@@, @@OVER@@ single errors; @@GPU@@ the error of the run on a card (gpu.json); @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l4.json')); P = D['programs']
e = lambda s: html.escape(s, quote=False)
MARK = 'self.layers = [nn.Linear(32, 32), nn.Linear(32, 32)]'


def code(n):
    s = re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
    return s.replace(MARK, '<mark>' + MARK + '</mark>') if n == 'puzzle' else s
def out(n): return e(D['puzzle']['list']['out'] if n == 'puzzle' else P[n]['out'])
def state():
    r = D['puzzle']['ModuleList']; w = max(map(len, r['state_dict']))
    return '\n'.join(f"{n:{w}s}  ({', '.join(map(str, s))}{',' if len(s) == 1 else ''})" for n, s in zip(r['state_dict'], r['shapes']))


FILL = {'CODE': code, 'OUT': out, 'ERR': lambda n: e(P[n]['error']), 'ERRM': lambda n: e(P[n]['error'].split(': ', 1)[1]), 'PRINT': lambda k: e(D['puzzle'][k]['print']), 'STATE': lambda _: state(), 'EMPTY': lambda _: e(D['empty']['error']),
        'LISTNET': lambda _: e(D['list net in float64']['error']), 'OVER': lambda _: e(D['tensor over a Parameter']['error'].split(': ', 1)[1]), 'GPU': lambda _: e(json.load(open(H + '/gpu.json'))['list net on a card']['error'].split(': ', 1)[1]), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
