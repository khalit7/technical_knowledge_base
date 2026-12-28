"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_mm_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value or
table rows), @@FILE name@@ (a program), @@LINE start@@ (the call after a comment of library.cu) and @@CUT name@@ (some lines of a program) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
fa = lambda p, n: re.findall(p, read(f'out/{n}.txt'), re.M)
V, OUT, ORD, TC = {}, {}, 137438953472 / 121e6, 137438953472 / 257e6
assert n0(ORD) == '1,136' and n0(TC) == '535'; row = lambda *c, on=0: f'<tr{" class=" + chr(34) + "on" + chr(34) if on else ""}>' + ''.join(f'<td class="n">{x[1:]}</td>' if x[:1] == '#' else f'<td>{x}</td>' for x in c) + '</tr>'

# ---- library.cu, distance.cu
L = read('out/library.txt').split('\n'); assert len(L) == 3; OUT['first'], OUT['right'], OUT['part'] = L
P = re.split(r'^start \d\n', read('out/page.txt'), flags=re.M)[1:]; assert len(P) == 3 and read('out/page.txt').count(', 0 wrong') == 6; OUT['page'] = '$ ./distance\n' + sorted(P)[1].strip()

# ---- the ladder: times, counters, waiting reasons
K = {'pl': 'plain', 'ti': 'tiles of 16', 'p4': '4 x 4 results', 'p8': '8 x 8 results', 'p84': '8 x 8 results, four numbers per read', 'lib': 'cuBLAS'}
us = {k: mid(fa(rf'^{n} \| (\d+) \|', 'ladder')) for k, n in K.items()}; assert max(float(x) for x in fa(r'^[a-z\d].*\| \d+ \| ([\d.e+-]+)$', 'ladder')) < 3.5e-4
G = {(r, k): mid(x) for r in ('512', '1024', '2048', '8192') for k, x in zip(('p4', 'p8', 'lib'), zip(*fa(rf'^size {r} x .*?\| 4 x 4 ([\d.]+) \| 8 x 8 ([\d.]+) \| cuBLAS ([\d.]+)', 'ladder')))}
def table(n):
    out = []
    for l in read(f'out/{n}.txt').split('\n'):
        if re.match(r'\s*[a-z].*\(', l) and '__' not in l.split('(')[0]: out.append((l.strip(), {}))
        elif m := re.match(r'\s*(\w+__[\w.:]+) +(?:\S+ +)?([\d.,]+)\s*$', l): out[-1][1][m[1]] = float(m[2].replace(',', ''))
    return out
C = table('counts'); ks = [c for c in C]; big = dict(zip(K, [c[1] for c in ks[-6:]])); assert 'plain' in ks[-6][0] and 'tiled' in ks[-5][0] and all('patch' in ks[-i][0] for i in (2, 3, 4)) and 'gemm' in ks[-1][0].lower(), [c[0] for c in ks[-7:]]
q = lambda k, s: next(v for n, v in big[k].items() if s in n); L2, DR, IN, AC, GL = 'xbar2l1tex', 'dram__', 'inst_executed.sum', 'issue_active', 'global_ld'
S = [c[1] for c in table('stalls')][-6:]; assert len(S) == 6; st = S[4]; reasons = {n.split('stalled_')[-1]: v for n, v in st.items() if 'pcsamp' in n and 'stalled_' in n}; tot = sum(reasons.values()); wait = tot - reasons.get('selected', 0) - reasons.get('not_selected', 0)
V['st sh'], V['st me'] = n0(100 * reasons['short_scoreboard'] / wait), n0(100 * reasons['long_scoreboard'] / wait); assert reasons['short_scoreboard'] == max(v for k, v in reasons.items() if k not in ('selected', 'not_selected')), reasons
for k in K: V |= {f'us {k}': n0(us[k]), f'sh {k}': n0(100 * ORD / us[k]), f'gb {k}': n1(q(k, L2) / 1e9), f'tb {k}': n0(q(k, L2) / 7e6), f'mb {k}': n0(q(k, DR) / 1e6), f'td {k}': n0(q(k, DR) / 1.7e6), f'in {k}': n0(q(k, IN) / 1e6), f'pi {k}': n0(100 * 2147483648 / q(k, IN)), f'ac {k}': n0(q(k, AC)), f'rd {k}': n1(q(k, GL) / 1e6)}
NM = {'pl': '1, plain', 'ti': '2, tiles of 16 × 16', 'p4': '3, 4 × 4 results per thread', 'p8': '4, 8 × 8 results per thread', 'p84': '5, four numbers with one read', 'lib': 'cuBLAS'}
V['ladder rows'] = '\n'.join(row(NM[k], '#' + V[f'us {k}'], '#' + V[f'sh {k}'] + ' %', '#' + V[f'gb {k}'], '#' + V[f'in {k}'], on=k == 'lib') for k in K)
V |= {'x0': n1(us['p8'] / us['lib']), 'x1': n1(us['p84'] / us['lib']), 'gpt lib': n1(G['512', 'lib']), 'gpt p4': n1(G['512', 'p4']), 'gpt p8': n1(G['512', 'p8']), 'gpt x0': n1(32 / G['512', 'lib'])}

V['in dp'] = n0(100 * (1 - q('p84', IN) / q('p8', IN))); smp = [{n.split('stalled_')[-1]: v for n, v in x.items() if 'pcsamp' in n and 'stalled_' in n} for x in (S[3], S[4])]; al = [sum(x.values()) / 1e3 for x in smp]
V |= {'in d': n0((q('p8', IN) - q('p84', IN)) / 1e6), 'rd d': n0((q('p8', GL) - q('p84', GL)) / 1e6), 'sa p8': n0(al[0]), 'sa p84': n0(al[1]), 'sa d': n0(round(al[0]) - round(al[1])), 'sa dl': n0((smp[0]['long_scoreboard'] - smp[1]['long_scoreboard']) / 1e3)}

# ---- the clock, the work of the SMs, and the product of the three shares
CK = {n: (mid(a), mid(b)) for n in ('only 32 bits', 'only 16 bits', 'ours', 'cuBLAS') for a, b in [zip(*fa(rf'^{n} \| (\d+) MHz .*? ([\d.]+) million million', 'clock'))]}; tick = 170 * 128 * 2; assert tick == 43520 and all(x == 'yes' for x in fa(r'^(?:ours|cuBLAS) .*driver: (\w+)', 'clock'))
CT = {k: mid(fa(rf'^{k} \| .*? \| (\d+) us \|', 'clock')) for k in ('ours', 'cuBLAS')}; assert all(abs(137438.953472 / CT[k] - CK[k][1]) < .1 for k in CT) and n0(tick * CK['only 32 bits'][0] / 1e6) == '126'
can = {k: tick * CK[k][0] / 1e6 for k in ('ours', 'cuBLAS')}; lsh = {k: 100 * CK[k][1] / can[k] for k in can}
V['clock rows'] = '\n'.join(row(t, *['#' + g(k) for k in ('ours', 'cuBLAS')], on=o) for t, g, o in (('time of one launch, µs', lambda k: n0(CT[k]), 0), ('clock, million ticks per second', lambda k: n0(CK[k][0]), 0), ('the ordinary units could do, million million per second', lambda k: n1(can[k]), 0), ('the kernel did', lambda k: n1(CK[k][1]), 0), ('share', lambda k: f'{lsh[k]:.0f} %', 1)))
V |= {'ck tl': n0(CT['cuBLAS']), 'ck canl': n1(can['cuBLAS']), 'ck didl': n1(CK['cuBLAS'][1]), 'ck pyf': n0(mid(fa(r'^float32 \| (\d+) MHz', 'clocktypes'))), 'ck c32': n0(CK['only 32 bits'][0]), 'ck p16': n0(CK['only 16 bits'][1]), 'ck sl': n0(lsh['cuBLAS']), 'ck so': n0(lsh['ours']), 'ck lib': n0(CK['cuBLAS'][0]), 'ck b16': n0(mid(fa(r'^bfloat16 \| (\d+) MHz', 'clocktypes')))}
bu = [100 * a / b for a, b in zip(*[[float(x.replace(',', '')) for x in fa(rf'sm__cycles_active.{w} cycle ([\d.,]+)', 'busy')] for w in ('avg', 'max')])]; assert len(bu) == 8 and len(fa(r'\((?:32, 3[0-3], 1|240, 2, 2|248, 2, 2|256, 2, 4|264, 2, 4)\)x', 'busy')) == 8; V |= {'bu 992': n0(bu[2]), 'bu 1024': n0(bu[4]), 'bu lib': n0(bu[5])}
sh3 = {k: (b, q(k, AC), 100 * 2147483648 / q(k, IN)) for k, b in (('p84', bu[4]), ('lib', bu[5]))}; pr = {k: a * b * c / 1e4 for k, (a, b, c) in sh3.items()}; assert abs(pr['p84'] - lsh['ours']) < 1.5 and abs(pr['lib'] - lsh['cuBLAS']) < 1.5, (pr, lsh)
V['why rows'] = '\n'.join(row(t, *[f'#{sh3[k][i]:.0f} %' for k in ('p84', 'lib')]) for i, t in enumerate(('time in which an average SM had work', 'ticks in which its schedulers started an instruction', 'instructions that calculate'))) + '\n' + row('<b>the product of the three</b>', *[f'#{pr[k]:.0f} %' for k in ('p84', 'lib')], on=1)

vr = {}
for n, t, e in fa(r'^(\d+ \d+ \d) (\d+) \| ([\d.e+-]+)$', 'variants'): vr.setdefault(n, []).append(t); assert float(e) < 3.6e-4
va = [mid(t) for t in vr.values()]; assert len(va) == 11 and list(vr)[0] == '32 1 0'; V['va us'] = n0(va[0]); V['va gain'] = n0(100 * (1 - va[3] / va[0])); assert va[3] == min(va) and list(vr)[3] == '32 8 0' and all(float(a) < float(b) for a, b in zip(vr['32 8 0'], vr['32 1 0'])); V['gpt p2'] = n1(mid(fa(r'2 x 2 ([\d.]+)', 'two'))); V['va lo'], V['va hi'] = n0(min(va[1:])), n0(max(va[1:]))

# ---- rounds, first call
R = {int(r): (int(b), mid([x[1] for x in t]), mid([x[2] for x in t])) for r, b, t in [(r, b, [y for y in fa(r'^(\d+) rows \| \d+ thread blocks \| ours (\d+) \| cuBLAS (\d+)', 'rounds') if y[0] == r]) for r, b in dict(fa(r'^(\d+) rows \| (\d+) thread blocks', 'rounds')).items()]}
V['round rows'] = '\n'.join(row(f'#{r:,}', f'#{R[r][0]:,}', '#' + n2(R[r][0] / 340), '#' + n0(R[r][1]), '#' + n0(R[r][2]), on=r == 4096) for r in (3840, 3968, 4096, 4224)); V |= {'rd small': n0(R[3968][1] - R[3840][1]), 'rd jump': n0(R[4096][1] - R[3968][1]), 'r5504': n0(R[5504][1]), 'r5376': n0(R[5376][1])}
F = [re.findall(r'\| ([\d.]+)', s) for s in re.split(r'^start \d\n', read('out/first.txt'), flags=re.M)[1:]]; f = [mid(x) for x in list(zip(*F))[:3]]; V |= {'fc create': n1(f[0]), 'fc first': n0(f[1]), 'fc second': n2(f[2]), 'fc big': n2(mid([x[4] for x in F])), 'fc big2': n2(mid([x[5] for x in F]))}

# ---- PyTorch: types, sizes, batches, bias
def lib(n):
    d = {}
    for a, t, r in fa(r'^(.+?) \| ([\d.]+) \| (.*)$', n): d.setdefault(a, []).append((t, r))
    return {a: (mid([x[0] for x in v]), v[0][1]) for a, v in d.items()}
T = lib('types'); ty = {k: T[k][0] for k in ('float32', 'TF32', 'float16', 'bfloat16', 'FP8')}; err = {k: float(re.search(r'usual ([\d.e+-]+)', T[k][1])[1]) for k in ty}; V['size'] = n0(float(fa(r'^usual size of a result ([\d.]+)', 'types')[0]))
fe = lambda e: f'{e:.6f}'.rstrip('0') if e < .001 else f'{e:.3f}' if e < .1 else f'{e:.2f}'
V['type rows'] = '\n'.join(row(n, f'#{b}', u, '#' + n0(ty[k]), '#' + fe(err[k]), on=k == 'bfloat16') for k, n, b, u in (('float32', 'float32', 23, 'ordinary'), ('TF32', 'TF32', 10, 'tensor cores'), ('float16', 'float16', 10, 'tensor cores'), ('bfloat16', 'bfloat16', 7, 'tensor cores'), ('FP8', 'FP8 (8 bits)', 3, 'tensor cores')))
V |= {'ty f32': n0(ty['float32']), 'ty b16': n0(ty['bfloat16']), 'ty x': n1(ty['float32'] / ty['bfloat16']), 'sh b16': n0(100 * TC / ty['bfloat16']), 'sh py': n0(100 * ORD / ty['float32'])}
pp = fa(r'^paper (\S+) \[(.*?)\] \[(.*?)\] ([\d.]+)$', 'types')[:3]; assert [p[3] for p in pp] == ['1.3741', '1.3739', '1.3984'], pp
Z = lib('sizes'); Z |= {f'(4096, 4096, 4096) {t}': (ty[t], Z[f'(4096, 4096, 4096) {t}'][1]) for t in ('float32', 'bfloat16')};   # one value for one quantity: the time of out/types.txt
z = lambda s, t: Z[f'{s} {t}']; kn = lambda r: ' + '.join('splitKreduce' if 'splitK' in x else re.sub(r'^(?:cutlass_80_)?(?:simt_|tensorop_)?(?:bf16_)?(\w*?gemm)_(?:relu_)?(?:bf16_)?(\d+x\d+)\w*?(?:_(align\d))?$', lambda m: m[1] + ' ' + m[2] + (' ' + m[3] if m[3] == 'align1' and 's1688' in m[1] else ''), x) for x in r.split(' ; ') if 'Memset' not in x)
V['size rows'] = '\n'.join(row('({} × {}) @ ({} × {})'.format(*[f'{int(x):,}' for x in (lambda a: (a[0], a[1], a[1], a[2]))(s.strip('()').split(', '))]), t.replace('float32', '32 bits') if t == 'float32' else t, f'<code>{kn(z(s, t)[1])}</code>', '#' + n1(z(s, t)[0]) if z(s, t)[0] < 100 else '#' + n0(z(s, t)[0])) for s, t in (('(512, 256, 1024)', 'float32'), ('(4096, 4096, 4096)', 'float32'), ('(4096, 4096, 4096)', 'bfloat16'), ('(8, 4096, 4096)', 'float32')))
V |= {f'al {t[0]}{n}': n0(z(f'(4096, 4096, {n})', t)[0]) for t in ('float32', 'bfloat16') for n in (4095, 4096, 4104)}; V['al f4096'], V['al b4096'] = V['ty f32'], V['ty b16']; assert 'align1' in z('(4096, 4096, 4095)', 'bfloat16')[1] and 'align8' in z('(4096, 4096, 4096)', 'bfloat16')[1]
A = lib('batch'); V |= {'ba cont': n0(A['transposed, contiguous() first'][0]), 'ba grad': n0(A['transposed, w requires grad'][0]), 'ba nog': n0(A['transposed, w requires grad, under no_grad'][0]), 'ba fold': n0(A['(8, 512, 4096) @ (4096, 4096)'][0]), 'ba one': n0(A['(4096, 4096) @ (4096, 4096)'][0]), 'ba own': n0(A['(8, 512, 4096) @ (8, 4096, 4096)'][0]), 'ba tr': n0(A['(512, 8, 4096).transpose(0, 1) @ (4096, 4096)'][0]), 'al bk': n0(z('(4096, 4095, 4096)', 'bfloat16')[0]), 'al br': n0(z('(4095, 4096, 4096)', 'bfloat16')[0]), 'adv deep': n0(2 * 1024 * 16384 * 1024 / z('(1024, 16384, 1024)', 'bfloat16')[0] / 1e6), 'adv big': n0(2 * 4096**3 / ty['bfloat16'] / 1e6)}; assert '128x32' in A['(8, 512, 4096) @ (8, 4096, 4096)'][1] and '128x32' in A['(512, 8, 4096).transpose(0, 1) @ (4096, 4096)'][1] and '128x64' in z('(1024, 16384, 1024)', 'bfloat16')[1]
B1, B2 = lib('bias'), lib('bias16'); tl = lambda x: re.search(r'(\d+x\d+)_', x)[1].replace('x', ' × ')
for k, n in (('mm', 'x @ w.t()'), ('add', 'x @ w.t() + b'), ('lin', 'F.linear')): x = B1[f'default bfloat16 (8192, 4096, 14336) {n}']; V |= {f'bi {k}': n0(x[0]), f'bk {k}': tl(x[1])}
x = B2['16384 bfloat16 (8192, 4096, 14336) F.linear']; V |= {'bi lin16': n0(x[0]), 'bk lin16': tl(x[1])}
V |= {'bi gelu': n0(B1['default bfloat16 (8192, 4096, 14336) F.gelu(F.linear)'][0]), 'bi act4': n0(B1['default bfloat16 (4096, 4096, 4096) _addmm_activation'][0]), 'bi gelu4': n0(B1['default bfloat16 (4096, 4096, 4096) F.gelu(F.linear)'][0]), 'bi act': n0(B1['default bfloat16 (8192, 4096, 14336) _addmm_activation'][0])}
V['adv bias'] = '\n'.join(row(s.strip('()'), t, *['#' + n0(B1[f'default {t} {s} {n}'][0]) for n in ('x @ w.t()', 'x @ w.t() + b', 'F.linear')], '#' + n0(B2[f'16384 {t} {s} F.linear'][0])) for t in ('float32', 'bfloat16') for s in ('(4096, 4096, 4096)', '(8192, 4096, 14336)'))

# ---- our own two kernels
O = {}
for n, py, la, o in fa(r'^(\d+) products .*?PyTorch ([\d.]+) \| launches (\d+) \| ours ([\d.]+)', 'own'): O.setdefault(int(n), []).append((py, la, o))
o = {n: (mid([x[0] for x in v]), int(v[0][1]), mid([x[2] for x in v])) for n, v in O.items()}; g = lambda x: n1(x) if x < 100 else n0(x)
cl = {}
for x in fa(r'^(\d+) compiled line \| largest difference ([\d.e+-]+) \| ([\d.]+) \| not compiled ([\d.]+) \| first call ([\d.]+) s \| triton_\w+ \(\[(\d+), 1, 1\], \[\d+, 1, 1\], ([\d.]+)\) \| @: .*? \| ours: \(.*?\], ([\d.]+)\)$', 'own'): assert float(x[1]) < 1e-6; cl.setdefault(int(x[0]), []).append(x)
assert all(int(x[0]) * 16 / 512 / int(x[5]) > .99 and round(int(x[0]) / int(x[5])) in (32, 64) for x in cl[4000000] + cl[100000]) and all(.7 < float(x[4]) < 1.4 for x in cl[1000])     # the text: 32 or 64 products in a thread block; about a second
cl = {n: [mid([x[i] for x in v]) for i in (2, 3, 6, 7)] for n, v in cl.items()}; assert abs(cl[4000000][0] / o[4000000][2] - 1) < .02; V |= {'sm un': n0(cl[4000000][1]), 'sm kc': n1(cl[100000][2]), 'sm ko': n1(cl[100000][3])}
V['small rows'] = '\n'.join(row(f'#{n:,}', '#' + g(a), '#' + g(cl[n][0]), '#' + g(c), on=n == 4000000) for n, (a, b, c) in o.items()); V |= {'sm x': n0(o[4000000][0] / o[4000000][2]), 'sm sh': n0(100 * 768 / 1.7 / o[4000000][2])}
w = [mid(x) for x in zip(*fa(r'^tail .*?x @ w (\d+) \| \+ b (\d+) \| gelu (\d+) \| PyTorch, all three (\d+) \| ours, x @ w (\d+) \| ours, all three (\d+)', 'own'))]; V |= dict(zip(('ow py', 'ow b', 'ow g', 'ow pyall', 'ow us', 'ow usall'), map(n0, w))); V['ow add'] = n0(w[3] - w[0]); assert abs(w[4] - w[5]) < 15
V['lda msg'] = 'invalid value'
if os.path.exists(f'{H}/out/listings.txt'): V['lda msg'] = re.search(r'Your turn 1.*(On entry to SGEMM +parameter number 8 had an illegal value)', read('out/listings.txt'))[1].replace('  ', ' '); m = re.search(r'P = 4.*?ours +(\d+) us', read('out/listings.txt')); V['p4 big'] = n0(round(int(m[1]), -2)) if m else '4,000'
else: V['p4 big'] = '4,000'

FILES = {n: read(n) for n in ('library.cu', 'distance.cu')}; own = read('own.cu'); D = FILES['distance.cu']
CUT = {'tiles': re.search(r'^  __shared__ [^\n]*', D, re.M)[0], 'fetch': re.search(r'^    for \(int i = me \* 4;[\s\S]*?^    \}\n', D, re.M)[0].rstrip(), 'tail': re.search(r'^  for \(int i = 0; i < P; i\+\+\)\n    for \(int j = 0; j < P; j\+\+\) \{[\s\S]*?^    \}\n', own, re.M)[0].rstrip(), 'small': re.search(r'^// one thread makes one product[\s\S]*?^\}', own, re.M)[0]}
CUT['tail'] = CUT['tail'].replace('      if (TAIL) {\n        v += bias[col + c + j];\n        v = 0.5f * v * (1 + erff(v * 0.70710678f));\n      }\n', '      v += bias[col + c + j];                          // the bias of this column\n      v = 0.5f * v * (1 + erff(v * 0.70710678f));      // GELU; 0.7071 is 1 / the square root of 2; erff: ready in CUDA\n'); assert 'TAIL' not in CUT['tail']
CUT = {k: re.sub(r'^' + re.match(' *', v)[0], '', v, flags=re.M) for k, v in CUT.items()}
line = lambda s: re.search(rf'^  // [^\n]*\n  (BLAS\([^\n]*\n)  show\("{s}', FILES['library.cu'], re.M)[1].strip()
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        for t, fn in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('LINE', line), ('CUT', CUT.__getitem__)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda k: e(fn(k[1])), s)
        sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s).replace('@@READING@@', '33 min, plus 13 in closed asides'))
else:
    data = dict(us=us, ord=ORD, tc=TC, l2={k: q(k, L2) / 7e6 for k in K}, gpt={k: G['512', k] for k in ('p4', 'p8', 'lib')}, rounds=[[r, *x] for r, x in R.items()], ty=ty, own=dict(small=[o[4000000][0], cl[4000000][0], o[4000000][2]], tail=[w[3], w[5]]))
    open(H + '/../parts/50_js_mm_data.js', 'w').write('// written by src/lesson14/fill.py from the recorded runs; do not edit by hand\nwindow.MMD=' + json.dumps(data, separators=(',', ':')) + ';\n')
