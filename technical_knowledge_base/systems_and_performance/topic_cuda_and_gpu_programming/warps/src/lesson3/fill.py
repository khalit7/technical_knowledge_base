"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_wp_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program or a piece of it),
@@ROWS name@@ (rows of a table) and @@TIME@@ filled in. Times on the page: the program start whose times are the middle ones; for single kernels the middle of the three starts."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); READING = '31 min, plus 8 in closed asides'
n0 = lambda x: f'{round(x):,}'
def starts(name):
    r = {}
    for l in read(f'out/{name}.txt').split('\n'):
        p = l.split(' | ')
        if len(p) >= 2 and p[0] != 'torch': assert len(p) < 3 or p[2] == '0', l; r.setdefault(p[0], []).append(float(p[1]))
    assert all(len(v) == 3 for v in r.values()), name; return r
T = {k: starts(k) for k in ('relu', 'loops', 'cures', 'long', 'grid', 'sort')}; mid = lambda g, k: sorted(T[g][k])[1]
def counts(g):
    r = {}
    for l in read(f'out/{g}.count.txt').split('\n'):
        p = l.split(' | '); th = int(p[1].split()[0]) * int(p[1].split()[-1]); r[p[0]] = (int(p[2]) / (th / 32), float(p[4]))      # instructions per warp, lanes per instruction
    return r
C = {k: counts(k) for k in ('bill', 'relu', 'loops', 'cures', 'short', 'grid')}
# ---- the puzzle: one of its three starts, the one in the middle at 128 alike
P = [re.findall(r'^ *(\d+) alike in a row: +(\d+) us, wrong: 0$', s, re.M) for s in re.split(r'start \d\n', read('out/puzzle.txt'))[1:]]; raw = re.split(r'start \d\n', read('out/puzzle.txt'))[1:]
assert [len(p) for p in P] == [8, 8, 8]; k = sorted(range(3), key=lambda j: int(P[j][7][1]))[1]; pz = {int(a): int(b) for a, b in P[k]}; lines = raw[k].rstrip().split('\n')
tm, ts = pz[1], pz[128]; im, lm = C['bill']['in a row 1']; is_, ls = C['bill']['in a row 128']; r = lambda g, v: round(C[g][v][0])
src, cs = read('puzzle.cu'), read('cases.cu')
def kernel(name): return re.search(r'__global__ void ' + name + r'\([\s\S]*?\n\}', cs)[0]
body = lambda name: re.search(r'  if \(i < n\) \{\n([\s\S]*?)\n  \}', kernel(name))[1]
OUT = {'puzzle two': '$ nvcc -arch=sm_120 puzzle.cu -o puzzle\n$ ./puzzle\n' + lines[0] + '\n...\n' + lines[7]}
FILES = {'puzzle.cu': src, 'arms': re.search(r'__global__ void arms[\s\S]*?\n\}', src)[0],
    'relus': '// (1) two arms, a write in each\nif (x[i] > 0) y[i] = x[i];\nelse y[i] = 0;\n\n// (2) one write\nfloat v = x[i];\nif (v < 0) v = 0;\ny[i] = v;\n\n// (3) a choice\ny[i] = x[i] > 0 ? x[i] : 0;',
    'choose': re.sub(r'^  ', '', body('choose_numbers'), flags=re.M).replace('\n  ', '\n').strip(), 'both': re.sub(r'^    ', '', body('do_both'), flags=re.M).strip()}
FILES['choose'] = re.sub(r'^    ', '', body('choose_numbers'), flags=re.M).strip()
for a in ('if (x[i] > 0) y[i] = x[i];', 'else y[i] = 0;', 'float v = x[i];', 'if (v < 0) v = 0;', 'if (i < n) y[i] = x[i] > 0 ? x[i] : 0;'): assert a in cs
K = [1, 2, 4, 6, 7, 8, 12, 16, 32]; sh = {q: (C['short'][f'short arms {q}, pattern 1'][0], (C['short'][f'short arms {q}, pattern 0'][0] + C['short'][f'short arms {q}, pattern -1'][0]) / 2) for q in (1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 32)}
kj = min(q for q in sh if sh[q][0] - sh[q][1] > 1); kp = max(q for q in sh if q < kj); f1 = lambda v: f'{v:.1f}'.replace('.0', '')
LO = {m: next(x for x in T['loops'] if x.startswith(m)) for m in ('one long', 'long ones')}; lo = {m: (mid('loops', x),) + C['loops'][x] for m, x in LO.items()}
cu = {(a, o): mid('cures', f'{a}, 500 steps, {o}') for a in ('plain if', 'choose the numbers', 'do both') for o in ('mixed', 'in order')}; two = mid('cures', 'two launches, 500 steps, in order'); lmix, lin = (mid('cures', f'plain if, 5000 steps, {o}') for o in ('mixed', 'in order')); pmix, pin = cu['plain if', 'mixed'], cu['plain if', 'in order']; ci = lambda a, o='mixed': n0(C['cures'][f'{a}, 500 steps, {o}'][0])
lcho = mid('long', 'choose the numbers, 5000 steps, mixed'); part0 = mid('sort', 'put the positive ones first, plus and minus 0.5'); ct, st = (lambda k: k * round(cu['choose the numbers', 'mixed'])), (lambda k: round(part0) + k * round(pin)); nch = next(k for k in range(1, 99) if st(k) < ct(k)); assert round(part0) + lin < lcho
wa = [int(v.replace(',', '')) for v in re.findall(r'(?:cycles|warps)_active\.sum +\w+ +([\d,]+)', read('out/present.txt'))]; wp1, wp2 = 4 * wa[1] / wa[0], 4 * wa[3] / wa[2]      # warps present in a quarter of an SM (smsp), times 4
gr = []; steps = lambda g, p, q: (p + q) / (2 if g in (32, 128) else 1); GN = {1: 'every second thread', 16: '16 in a row', 32: '32 in a row', 128: 'the first half of each thread block', -2: 'one thread in 32', -3: 'half, by chance'}
for key in T['grid']: _, g, p, q = key.split(); g, p, q = int(g), int(p), int(q); gr.append([g, p, q, int(C['grid'][key][0] + .5), C['grid'][key][1], int(mid('grid', key) + .5), steps(g, p, q)])
over = [x[3] - x[6] * 7 / 4 for x in gr]; assert len(gr) == 54
sort, part = mid('sort', 'sort, plus and minus 0.5'), mid('sort', 'put the positive ones first, plus and minus 0.5'); up = lambda x: n0(-(-x // 1))
turn = sorted(int(x) for x in re.findall(r'48 alike in a row: +(\d+) us, wrong: 0', read('out/turn.txt'))); assert len(turn) == 3; turn = turn[1]
spread = max([(max(v) - min(v)) / min(v) for g in T for v in T[g].values()] + [(max(c) - min(c)) / min(c) for c in zip(*[[int(b) for _, b in p] for p in P])])
V = {'tm': n0(tm), 'ts': n0(ts), 'td': n0(tm - ts), 'im': n0(im), 'is': n0(is_), 'rest': str(round(is_) - 875), 'restm': str(round(im) - 1750), 'ri': f'{im / is_:.2f}', 'rt': f'{tm / ts:.2f}', 'ss': str(round(100 * 555 / ts)), 'sm': str(round(100 * 555 / tm)), 'lm': f'{lm:.1f}',
     'kp': str(kp), 'kj': str(kj), 'rl': f"{lo['one long'][0] / lo['long ones'][0]:.1f}", 'sort': n0(sort), 'part': n0(part), 'cnum': n0(cu['choose the numbers', 'mixed']) , 'turn': n0(turn), 'tguess': n0(ts + (tm - ts) / 3), 'icho': ci('choose the numbers', 'in order'), 'ipin': ci('plain if', 'in order'), 'cboths': n0(cu['do both', 'in order']), 'pmix': n0(pmix), 'pin': n0(pin), 'psave': n0(round(pmix) - round(pin)), 'two': n0(two), 'nsort': f'{round(sort) / (round(pmix) - round(pin)):.1f}', 'nsortup': str(int(sort / (pmix - pin)) + 1), 'npart': f'{part / (round(pmix) - round(pin)):.1f}', 'npartup': str(int(part / (pmix - pin)) + 1), 'nchup': str(nch), 'lcho': n0(lcho), 'lsplit': n0(round(part) + round(lin)), 'lmix': n0(lmix), 'lin': n0(lin), 'lsave': n0(round(lmix) - round(lin)), 'spin': str(round(100 * 555 / pin)), 'tl1': n0(lo['one long'][0]), 'tl2': n0(lo['long ones'][0]), 'li1': n0(lo['one long'][1]), 'li2': n0(lo['long ones'][1]), 'rli': f"{lo['one long'][1] / lo['long ones'][1]:.1f}", 'wp1': f'{wp1:.0f}', 'wp2': f'{wp2:.0f}', 'cnums': n0(cu['choose the numbers', 'in order']), 'cboth': n0(cu['do both', 'mixed']), 'iboth': ci('do both'),
     'lanes relu': f"{C['relu']['relu, two writes'][1]:.2f}", 'lanes on': re.search(r'relu_two_writes[\s\S]*?pred_on\S+ +([\d.]+)', read('out/present.txt').split('relu_one_write(')[0])[1], 't16': n0(pz[16]), 't32': n0(pz[32]), 'gridlo': n0(min(over)), 'gridhi': n0(max(over)), 'spread': f'{100 * spread:.0f}', 'date': '27 December 2026'}
tr = lambda cells, on=0: f'<tr{" class=on" if on else ""}>' + ''.join(cells) + '</tr>'; n = lambda v: f'<td class="n">{v}</td>'; t = lambda v: f'<td>{v}</td>'
ROWS = {'bill': '\n'.join(tr([n(a), n('1,000' if a < 32 else '500'), n(n0(C['bill'][f'in a row {a}'][0])), n(n0(pz[a]))], a in (1, 128)) for a in pz),
    'relu': '\n'.join(tr([t(b), n(r('relu', a)), n(n0(mid('relu', a)))]) for a, b in (('relu, two writes', '(1) two arms, a write in each'), ('relu, one write', '(2) one write'), ('relu, choice', '(3) a choice'), ('copy only', 'copy only'))),
    'short head': ''.join(f'<th class="n">{q}</th>' for q in K), 'short': tr([t('mixed warps')] + [n(f1(sh[q][0])) for q in K]) + '\n' + tr([t('pure warps')] + [n(f1(sh[q][1])) for q in K]),
    'loops': '\n'.join(tr([t(a), n(b), n(n0(lo[m][0]))]) for m, a, b in (('one long', 'one long in each warp'  , '10,000'), ('long ones', 'long ones side by side', '1,281 on average'))),
    'choice': '\n'.join(tr([n(k), n(n0(ct(k))), n(n0(st(k)))], k == nch) for k in (1, nch - 1, nch, 20)),
    'grid': '\n'.join(tr([t(GN[x[0]]), n(n0(x[1])), n(n0(x[2])), n(n0(x[6])), n(n0(x[3])), n(f'{x[4]:.1f}'), n(n0(x[5]))]) for x in gr)}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('ROWS', ROWS, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], s)
        sys.stdout.write(s)
else:
    data = dict(puzzle=[[a, b] for a, b in pz.items()], grid=[x[:6] for x in gr], short=[[q, round(a, 1), round(b, 1)] for q, (a, b) in sh.items()], jump=kj, cures=[[b, round(cu[a, 'mixed']), round(cu[a, 'in order'])] for a, b in (('plain if', 'the plain if'), ('choose the numbers', 'choose the numbers, one loop'), ('do both', 'calculate both, then choose'))])
    open(H + '/../parts/50_js_wp_data.js', 'w').write('// written by src/lesson3/fill.py from the recorded runs; do not edit by hand\nwindow.WPD=' + json.dumps(data, separators=(',', ':')) + ';\n'); print({k: V[k] for k in V})
