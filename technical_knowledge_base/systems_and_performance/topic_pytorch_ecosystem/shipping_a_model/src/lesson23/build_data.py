"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ what it printed (@@OUT f 1@@: its part 1, counted from 0, between empty lines); @@PART f|a|b@@ the lines of code/f.py from the first that contains a to the next that contains b, moved to the left; @@ERR f@@ the last lines of its error; @@MS n@@ time n of rough.json; @@FIX n@@, @@ROW n@@ the fixed cost and the cost of a row for weight n; @@ATLATER n@@ what they say for 64 rows; @@PIECE k@@, @@CALL off@@ further rough times; @@CPU@@ the processor; @@T@@ the reading time."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l23.json')); R = json.load(open(H + '/rough.json'))
e = lambda s: html.escape(s, quote=False)
code = lambda n: re.sub(r'(?m)(#(?!\\d).*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def part(n):
    f, a, b = n.split('|'); L = code(f).split('\n'); i = next(k for k, s in enumerate(L) if html.escape(a, quote=False) in s); j = next(k for k in range(i, len(L)) if html.escape(b, quote=False) in L[k]); L = L[i:j + 1]
    d = min(len(s) - len(s.lstrip()) for s in L if s.strip()); return '\n'.join(s[d:] for s in L)
MS = [l.split(',')[1].rsplit(' ms', 1)[0].split()[-1] for l in R['speed'].replace('input too', 'input').replace('bits, input', 'bits input').split('\n')]
ms = lambda v: f'{float(v):,.0f}' if float(v) >= 100 else v
SPEED = lambda k: ','.join(f'{float(MS[i]) / float(MS[k]):.3f}' for i in (k + 1, k + 2, k + 3))
M = [float(v) for v in MS]; ROW = [(M[8 + i] - M[i]) / 511 for i in range(4)]; FIX = [M[i] - ROW[i] for i in range(4)]   # two columns: 511 rows more
call = lambda c, k: f"{st.median(r[k][0] for r in R['one call, check ' + c]):.1f}"
FILL = {'ROW': lambda n: f'{ROW[int(n)]:.3f}', 'FIX': lambda n: f'{FIX[int(n)] + 0:.1f} ms' if FIX[int(n)] >= .05 else 'about 0', 'ATLATER': lambda n: ms(f'{FIX[int(n)] + 64 * ROW[int(n)]:.1f}'), 'PIECE': lambda n: f"{R['pieces'][n][0]:.1f}", 'CHEAPER': lambda _: f'{ROW[0] / ROW[2]:.0f}', 'DEARER': lambda _: f'{ROW[3] / ROW[0]:.0f}', 'CROSS': lambda _: f'{(FIX[2] - FIX[0]) / (ROW[0] - ROW[2]) / 10:.0f}0', 'CALL': lambda c: call(c, 'float32'), 'CALLSMALL': lambda _: call('on', '8 bits'), 'BETTER': lambda _: f"{100 * D['how far, 4 bits']['better']:.1f}",
    'SPEED': lambda n: SPEED({'1': 0, '2': 4, '3': 8}[n]), 'ERR': lambda n: e(D['errors'][n]), 'MS': lambda n: ms(MS[int(n)]), 'ROUGH': lambda _: e(R['speed']), 'CPU': lambda _: R['processor'], 'PART': part, 'CODE': code, 'OUT': lambda n: e(D['programs'][n.split()[0]].split('\n\n')[int(n.split()[1])] if ' ' in n else D['programs'][n]), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: ([^@]*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
