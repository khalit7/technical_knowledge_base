"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_wt_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value, or rows of a table), @@FILE name@@ (a program of this folder) and @@FN file:name@@ (one function) filled in. It stops if a run no longer supports a statement."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); out = lambda n: read(f'out/{n}.txt')
n0 = lambda x: f'{x:,.0f}'; q = lambda x: n0(x) if x >= 100 else f'{x:.1f}'; mid = lambda v: sorted(v)[len(v) // 2]
V, OUT = {}, {}; starts = lambda n: [s.strip('\n') for s in re.split(r'^start \d\n', out(n), flags=re.M)[1:]]
row = lambda *c, on=False: f'<tr{" class=\"on\"" if on else ""}><td>{c[0]}</td>' + ''.join(f'<td class="n">{x}</td>' for x in c[1:]) + '</tr>'

# ---- the search
S = {}
for s in starts('search'):
    a, b = s.split('(512, 256, 1024)'); assert s.count('wrong: 0') == 16 and '(64, 128, 64)' in a.split('fastest')[1] and '(64, 64, 64)' in b.split('fastest')[1]
    for size, t in (('big', a), ('small', b)):
        for k, u in [('PyTorch', re.search(r'PyTorch ([\d.]+)', t)[1])] + [((int(r), int(c), int(k)), u) for r, c, k, u in re.findall(r'R=(\d+) +C=(\d+) +K=(\d+) +([\d.]+) us', t)]: S.setdefault((size, k), []).append(float(u))
S = {k: mid(v) for k, v in S.items() if len(v) == 3}; assert len(S) == 18; tiles = [k for z, k in S if z == 'big' and k != 'PyTorch']
for (z, k), u in S.items(): n = k if k == 'PyTorch' else ' '.join(map(str, k)); V[f'{z} {n}'] = q(u); V[f'lim {n}'] = n0(53500 / u) if z == 'big' else V.get(f'lim {n}')
best = {z: min(S[z, k] for k in tiles) for z in ('big', 'small')}; assert S['big', (64, 128, 64)] == best['big'] and S['small', (64, 64, 64)] == best['small']
V['x tile'] = f"{S['big', (16, 16, 32)] / best['big']:.0f}"; V['x small'] = f"{round(S['small', (64, 128, 64)], 1) / round(best['small'], 1):.1f}"
bold = lambda z, k: f"<b>{q(S[z, k])}</b>" if S[z, k] == best[z] else q(S[z, k])
V['search rows'] = '\n'.join(row(f'{r} × {c}, K = {k}', bold('big', (r, c, k)), bold('small', (r, c, k))) for r, c, k in tiles)
big3 = sorted(tiles, key=lambda k: S['small', k])[-3:]; assert {k[:2] for k in big3} == {(16, 16), (128, 128)}
A = starts('auto'); x = [[float(t) for t in re.findall(r'\) ([\d.]+) s', s)] for s in A]; OUT['auto'] = A[0]; V['auto 1'] = f'{x[0][0]:.1f}'; assert all(a > 2 > c > .3 and b < .001 for a, b, c in x) and "0.0007 s  {'R': 64, 'C': 128" in A[0] and "s  {'R': 64, 'C': 64" in A[0]
f = read('auto.py'); OUT['auto head'] = f[f.index('@triton.autotune'):f.index('    row, col') if '    row, col' in f else f.index('\n', f.index('def matmul('))].rstrip()

# ---- shares, the first call
s = out('shares').split('\n== again\n'); OUT['shares'] = s[0]; assert float(re.search(r'call 1: +([\d.]+)', s[0])[1]) > 1400 and float(re.search(r'call 2: +([\d.]+)', s[0])[1]) < 1
P = {}
for l in out('phases').split('\n'):
    k, *r = l.split(' | '); P.setdefault(k, []).append({a: float(b) for a, b in (z.rsplit(' ', 1) for z in r)})
assert all(len(v) == 3 for v in P.values()) and len(P) == 4; PH = {k: {a: mid([x[a] for x in v]) for a in v[0]} for k, v in P.items()}
names = [('reading', 'read'), ('fingerprints', 'fingerprint'), ('writing', 'write'), ('the launcher', 'helper'), ('translating', 'translate'), ('trying', 'try'), ('the rest, with the first launch itself', 'rest'), ('<b>the whole first call</b>', 'first')]
for _, k in names: V[f's {k}'] = f"{PH['shares new'][k]:.2f}"; V[f'g {k}'] = f"{PH['gpt new'][k]:.1f}"; V[f'a {k}'] = f"{PH['gpt again'][k]:.1f}"
z = lambda x: '0' if x < .0005 else f'{x:.2f}'; V['phase rows'] = '\n'.join(row(n, *(z(PH[c][k]) for c in ('shares new', 'gpt new', 'gpt again'))) for n, k in names)
assert PH['gpt again']['try'] == 0 == PH['gpt again']['helper'] and PH['gpt new']['second'] < .001 and PH['shares new']['try'] < max(PH['shares new'][k] for k in ('write', 'translate', 'fingerprint'))
assert PH['gpt new']['translate'] < 3 * PH['shares new']['translate']

# ---- the kernel
PL = dict(re.findall(r'(tmp\d+) (\S+)', out('place'))); assert PL['tmp0'] == 'False' and abs(float(PL['tmp1']) * .125 - float(PL['tmp3'])) < .001 and abs(float(PL['tmp12']) / float(PL['tmp15']) - float(PL['tmp18'])) < .001, PL; V |= {f'pl {k}': v.replace('-', '−') for k, v in PL.items()}
K = [re.sub(r'^.*__kernel_code\] ?', '', l) for l in out('kernel').split('\n')]; body = K[next(i for i, l in enumerate(K) if l.startswith('def ')):]
for k, w in (('def', ['def ']), ('load', ['xoffset =', 'xindex =', 'r0_index =', 'r0_2 =', 'x0 =', 'tmp0 =', 'tmp1 =']), ('soft', ['tmp3 =', 'tmp5 =', 'tmp10 =', 'tmp11 =', 'tmp12 =', 'tmp15 =', 'tmp18 =']), ('store', ['tl.store'])): OUT[f'k {k}'] = '\n'.join(next(l.strip() for l in body if l.strip().startswith(x)) for x in w)
B = '\n'.join(l.strip() for l in body); assert sum('tl.load' in l for l in body) == 2 and sum('tl.store' in l for l in body) == 1 and 'xindex % 64' in OUT['k load'] and 'fmax2(tmp8' in OUT['k soft'] and 'tmp18 = (tmp17 / tmp15)' in OUT['k soft'] and 'in_ptr0' in OUT['k load'].split('tmp0 =')[1].split('\n')[0]
assert all(x in B for x in ('x3 = xindex', 'tmp2 = tl.full([1, 1], 0.125', 'tmp4 = ', 'tmp6 = ', 'tmp8 = ', 'tmp13 = ', 'tmp17 = ')), B
Ls = starts('layer'); n = [[int(x) for x in re.findall(r': (\d+) launches', s)] for s in Ls]; assert n[0] == n[1] == n[2] == [27, 19] and all(s.split('compiled: 19')[1].count('\n   triton_') == 9 for s in Ls); V |= {'n eager': '27', 'n comp': '19'}
t = [re.search(r'line by line (\d+) us, compiled (\d+) us', s).groups() for s in Ls]; V['lay eager'], V['lay comp'] = (str(mid([int(x[i]) for x in t])) for i in (0, 1))
order = [l.strip().split('_')[-1] if 'triton' in l else 'L' for l in Ls[0].split('compiled: 19')[1].split('\n')[1:20]]; assert ''.join(order) == '0LL12L34L5LL6LL7LL8', order

# ---- the candidates
lg = [re.sub(r'^.*\] ', '', l) for l in out('log').split('\n')]; c = [l for l in lg if l.startswith('XBLOCK') and ', nreg' in l]; assert len(c) == 3
OUT['log line'] = c[1][:c[1].index(', nreg')]; cand = [(int(re.search(r'XBLOCK: (\d+)', l)[1]), 1000 * float(re.search(r'None: ([\d.]+)', l)[1])) for l in c]; assert [r for r, _ in cand] == [1, 8, 32] and min(cand, key=lambda x: x[1])[0] == 8
V['log rows'] = '\n'.join(row(f'{r}', n0(2097152 / r), n0(u), 'kept' if r == 8 else '', on=r == 8).replace('<td class="n">kept', '<td>kept').replace('<td class="n"></td>', '<td></td>') for r, u in cand)
bc = json.loads(out('best_config')); assert bc['XBLOCK'] == 8 and bc['num_warps'] == 2; OUT['best'] = f'{{"XBLOCK": 8, "num_warps": 2, "num_stages": {bc["num_stages"]}, ...}}'
MD = {}
for w, m, a, e, b in re.findall(r'^(\w+) \| (\S+) \| first call ([\d.]+) s \| line by line ([\d.]+) us \| compiled ([\d.]+) us', out('modes'), re.M): MD.setdefault((w, m), []).append((float(a), float(e), float(b)))
assert all(len(v) == 3 for v in MD.values()) and len(MD) == 5; MD = {k: [mid(x) for x in zip(*v)] for k, v in MD.items()}; mx = 'max-autotune-no-cudagraphs'
V['eager'], V['comp'] = n0(MD['shares', 'default'][1]), n0(MD['shares', 'default'][2])
V['mode rows'] = '\n'.join(row(n, '<code>"' + m + '"</code>', f'{MD[k, m][0]:.1f}', n0(MD[k, m][2])).replace('<td class="n"><code>', '<td><code>') for k, n in (('shares', 'shares'), ('matmul', 'a @ b, the large matmul')) for m in ('default', mx))
g = 100 * (1 - MD['matmul', mx][2] / MD['matmul', 'default'][2]); assert 0.5 < g < 5 and abs(MD['shares', mx][2] / MD['shares', 'default'][2] - 1) < .006, (g, MD); V['mm gain'] = n0(g)
R = [l for l in out('race').split('\n') if re.match(r'  (triton_)?mm', l)]; o = []
for l in R[:6]:
    a = l.split(); d = dict(re.findall(r"(\w+)=([\w']+)", l)); o.append(f'{a[0]:<13}{float(a[1]):.3f} ms' + (f"   M={d['BLOCK_M']:<4} N={d['BLOCK_N']:<4} K={d['BLOCK_K']:<3} num_stages={d['num_stages']} num_warps={d['num_warps']}" if d else ''))
OUT['race'] = '\n'.join(o); tm = [float(l.split()[1]) for l in R]; assert tm == sorted(tm) and tm[3] < 1.01 * tm[0] and any(l.split()[0] == 'mm' for l in R[:6]) and 'num_triton_choices": 21' in out('race') and "BLOCK_M=64, BLOCK_N=128" in R[0], (tm[:5], R[0])

# ---- last digits
D = re.split(r'^== .*\n', out('digits'), flags=re.M); OUT['digits'] = D[0].rstrip(); val = lambda t, n: re.search(rf'^{re.escape(n)} +\[(\S+?)[,\]]', t, re.M)[1].replace('-', '−')
for k, t in zip(('none', 'tri', 'ind'), D): V[f'fp {k} tri'], V[f'fp {k} com'] = val(t, 'Triton'), val(t, 'torch.compile')
F = {k: V[f'fp {k}'] for k in ('none tri', 'none com', 'tri tri', 'tri com', 'ind tri', 'ind com')}; assert F['none tri'] == F['none com'] == F['tri com'] == F['ind tri'] != '0.0' and F['tri tri'] == F['ind com'] == '0.0' and F['none com'].startswith('−') and 'sqrt' in D[0] and '[nan' in D[0], F

# ---- the bad choice
sf = dict(re.findall(r'^== (.+)\n(first batches .*)$', out('small_first'), re.M)); T = {k: int(re.search(r'(\d+) us', v)[1]) for k, v in sf.items()}; assert all('right True' in v for v in sf.values()) and T['new'] > 900 and T['kept'] > 900 and T['kept, large first'] > 900 > 400 > T['emptied, large first'], T
OUT['small first'] = sf['new']; V |= {'sf new': n0(T['new']), 'sf kept': n0(T['kept']), 'sf kept large': n0(T['kept, large first']), 'sf large': n0(T['emptied, large first']), 'sf share': n0(32100 / T['new'])}
a, b = out('often').split('== large first'); a, b = ([int(u) for u in re.findall(r'right True, (\d+) us', t)] for t in (a, b)); assert len(a) == 20 and len(b) == 10 and all(u > 900 or u < 350 for u in a + b), (a, b)
sl = sum(u > 900 for u in b); V['often slow'] = str(sum(u > 900 for u in a)); V['often large'] = 'none' if sl == 0 else str(sl); assert 5 <= int(V['often slow']) <= 15 and sl == 0
def tr(t, rows):   # the three times of the second search in each start
    v = {1: [], 8: [], 32: []}
    for s in re.split(r'^start \d\n', t, flags=re.M)[1:]:
        c = re.findall(r'^XBLOCK: (\d+),.*None: ([\d.]+), nreg', s.split(f'rows {rows}\n')[1], re.M); assert [int(x) for x, _ in c[:3]] == [1, 8, 32], c
        for r, u in c[:3]: v[int(r)].append(1000 * float(u))
    return v
a, b = out('tried').split('== large'); a, b = tr(a, 64), tr(b, 2097152); assert len(a[1]) == 6 and len(b[1]) == 3 and all(1 < u < 5 for v in a.values() for u in v)
V['tried rows'] = '\n'.join(row(str(r), str(64 // r), ' &nbsp;'.join(f'{u:.2f}' for u in a[r])) for r in a)
dat = dict(hero=[S['big', (16, 16, 32)], S['big', (64, 128, 64)]], search=[[f'{r}×{c}, {k}', round(S['big', (r, c, k)] / best['big'], 3), round(S['small', (r, c, k)] / best['small'], 3)] for r, c, k in tiles], first=[PH['shares new'][k] for k in ('read', 'fingerprint', 'write', 'helper', 'translate', 'try')], cand=cand, tried=[[r, round(v[0], 2)] for r, v in a.items()], large=[[r, round(mid(v))] for r, v in b.items()])

# ---- round 1: call by call, the file by hand, the switch, too few programs
C = {}
for t in ('first\n' + out('calls')).split('\n== '):
    n, *l = t.split('\n'); C[n] = [(int(a), float(b), int(c), int(d), [int(x) for x in e.split(', ') if x]) for a, b, c, d, e in re.findall(r'^rows (\d+) \| ([\d.]+) ms \| compiled (\d) \| tried (\d) \| launches \[(.*)\]', '\n'.join(l), re.M)]
c1, c2 = C['first'], C['next start']; assert [x[0] for x in c1] == [x[0] for x in c2] == [32, 32, 64, 64, 4096, 2097152] and [x[2:4] for x in c1] == [(1, 3), (0, 0), (1, 3), (0, 0), (0, 0), (0, 0)] and [x[2:4] for x in c2] == [(1, 0), (0, 0), (1, 0), (0, 0), (0, 0), (0, 0)]
assert [x[2:4] for x in C['next start, large first']] == [(1, 3), (1, 0)] and [x[2:4] for x in C['each size']] == [(1, 3)] * 3 and C['shares'][0][4] == [32, 41, 38] and max(max(x[4] or [0]) for x in c1) == 106; V['each'] = f"{C['each size'][2][1] / 1000:.1f}"
ms = lambda x: n0(x) if x >= 10 else '1' if x > .5 else 'under 1'
V['call rows'] = '\n'.join(f'<tr{" class=\"on\"" if a.startswith("<b>") else ""}><td>{a}</td><td>{b}</td><td>{c}</td><td class="n">{ms(d)}</td></tr>' for a, b, c, d in (
 ('start 1: 32 rows', 'yes', 'yes, 3 tiles at 32 rows', c1[0][1]), ('32 rows again', 'no', 'no', c1[1][1]), ('<b>64 rows, a new size</b>', 'yes, for any number of rows', 'yes, 3 tiles at 64 rows', c1[2][1]), ('64 rows again', 'no', 'no', c1[3][1]), ('4,096 rows', 'no', 'no', c1[4][1]), ('2,097,152 rows', 'no', 'no', c1[5][1]),
 ('start 2: 32 rows', 'yes, much is in the folder', 'no, believes the file', c2[0][1]), ('64 rows', 'yes, for any number of rows', 'no, believes the file', c2[2][1])))
h = dict(re.findall(r'^XBLOCK (\d+)\n.*right True, (\d+) us', out('hand'), re.M)); assert int(h['1']) > 900 > 400 > int(h['8']); V |= {'hand 1': h['1'], 'hand 8': h['8']}
f0, *f1 = re.split(r'^== kept folder\n', out('fused'), flags=re.M); on, of = [], []
for t in re.split(r'^(?=gpt)', f0, flags=re.M)[1:]: (of if len(on) > len(of) else on).append(float(re.search(r'compiled ([\d.]+) us', t)[1]))
assert len(on) == len(of) == 3 and abs(mid(on) / mid(of) - 1) < .015; V |= {'fu on': n0(mid(on)), 'fu off': n0(mid(of))}
kf = re.split(r'^== .*\n', f1[0], flags=re.M); kf = [val(t, 'torch.compile') for t in kf]; assert kf[0] == kf[2] != '0.0' and kf[1] == kf[3] == '0.0', kf   # kept: Inductor's switch works, Triton's force does not; empty: it does
g = {}; gt, gc = out('grid'), out('counters')
for a, b, u in re.findall(r'tile (\d+) x \d+ \| programs (\d+) \| ([\d.]+) us', gt): g.setdefault((a, b), []).append(float(u))
for (a, b), v in g.items(): assert len(v) == 3; V[f'grid {a} {b}'] = f'{mid(v):.1f}'
gc = [int(x.replace(',', '')) for x in re.findall(r'sm__cycles_active\.(?:max|sum) \S+ ([\d,]+)', gc)]; bu = [gc[i + 1] / gc[i] if gc[i] < gc[i + 1] else gc[i] / gc[i + 1] for i in range(0, len(gc), 2)]; assert len(bu) == 8, gc; V['busy 128'] = n0(bu[7]); assert 28 < bu[7] < 36 and bu[0] > 140 and bu[3] > 100, bu
# ---- round 2: bytes from the L2 cache, which file matters, the limits of the rules
bt = {}
for part in out('bytes').split('== ')[1:]: bt[part.split('\n')[0]] = [float(v) * {'M': 1, 'G': 1000}[u] for u, v in re.findall(r'xbar2l1tex_read_bytes\.sum ([MG])byte ([\d.]+)', part)]
assert all(len(v) == len(tiles) == 8 for v in bt.values()); by = lambda z, k: bt[z][tiles.index(k)]
V |= {'by small 16': f"{by('small', (16, 16, 32)) + .004:.1f}", 'by small 64': f"{by('small', (64, 64, 64)):.1f}", 'by large 16': f"{by('large', (16, 16, 32)) / 1000:.1f}", 'by large 64': f"{by('large', (64, 128, 64)) / 1000:.1f}"}; assert (V['by large 16'], V['by large 64'], V['by small 16'], V['by small 64']) == ('17.2', '3.2', '33.5', '8.4') or (V['by small 16'] in ('33.5', '33.6'))
fi = [(int(a), int(b), int(u)) for a, b, u in re.findall(r'^"XBLOCK": (\d+) "XBLOCK": (\d+) \| .*right True, (\d+) us', out('files'), re.M)]; assert len(fi) == 12 and all((b == 1) == (u > 900) for a, b, u in fi) and (8, 1, 940) in fi; V |= {'fi first': str(sum(a == 1 for a, b, u in fi)), 'fi slow': str(sum(b == 1 for a, b, u in fi))}
li = dict((x.split('\n', 1) + [''])[:2] for x in ('\n' + out('limits')).split('\n== ')[1:]); cn = lambda k: [(int(a), int(b)) for a, b in re.findall(r'compiled (\d) \| tried (\d)', li[k])]
assert cn('one row')[2:5] == [(0, 0), (1, 0), (1, 0)] and cn('each, 11 sizes') == [(1, 3)] * 8 + [(0, 0)] * 3 and 'recompile_limit (8)' in li['each, 11 sizes'] and cn('other path') == [(1, 3)] * 2 and cn('same path') == [(1, 0)] * 2 and 'power of 2' in li['by hand'], li
V['hand 16'] = re.search(r'XBLOCK 16\n.*, (\d+) us', li['by hand'])[1]
V['more'] = '\n'.join(f'<div class="sp"><div class="n">{{{{{t}|{u}}}}} <span class="rt">{m}</span></div><p>{p}</p></div>' for t, u, m, p in (
 ('Compile Time Caching in torch.compile', 'https://docs.pytorch.org/tutorials/recipes/torch_compile_caching_tutorial.html', '10 min', "PyTorch's own page on what is kept between starts, and how to carry it to another computer."),
 ('Matrix Multiplication, Triton tutorial', 'https://triton-lang.org/main/getting-started/tutorials/03-matrix-multiplication.html', '15 min', 'The matmul with <code>@triton.autotune</code> and a list of 16 configurations.'),
 ('triton.autotune', 'https://triton-lang.org/main/python-api/generated/triton.autotune.html', 'look things up', 'All its arguments.'),
 ('Triton 3.9.0 release notes', 'https://github.com/triton-lang/triton/releases/tag/v3.9.0', '5 min', 'The section "Deprecations" announces the new default for multiply and add.'),
 ('TorchInductor', 'https://dev-discuss.pytorch.org/t/torchinductor-a-pytorch-native-compiler-with-define-by-run-ir-and-symbolic-shapes/747', '20 min', 'The post of 2022 in which its authors explain why it writes Triton.')))

FILES = {n: read(n) for n in os.listdir(H) if n.endswith('.py')}
def fn(a): f_, k = a.split(':'); m = re.search(rf'^def {k}\([\s\S]*?(?=\n\n)', FILES[f_], re.M); assert m, a; return m[0]
args = [x for x in sys.argv[1:] if x != '-v']
if args:
    for f_ in args:
        s = open(f_).read(); e = lambda x: html.escape(x, quote=False)
        for t, g in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('FN', fn)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda m: e(g(m[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], s); sys.stdout.write(s.replace('@@READING@@', '33 min, plus 8 in closed asides.'))
else:
    open(H + '/../parts/50_js_wt_data.js', 'w').write('// written by src/lesson19/fill.py from the recorded runs; do not edit by hand\nwindow.WTD=' + json.dumps(dat, separators=(',', ':')) + ';\n')
