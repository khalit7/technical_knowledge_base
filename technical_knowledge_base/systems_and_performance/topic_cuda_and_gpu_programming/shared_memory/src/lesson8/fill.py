"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_sm_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder) and @@KERNEL file:name@@ (one function of a program) filled in; @@KERNELW ...@@ is the kernel with the line const int W above it."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
parts = {m[1]: m[2].rstrip() for m in re.finditer(r'== (.+)\n([\s\S]*?)(?=\n== |\Z)', read('out/page.txt'))}
assert parts['plain'] == parts['tiled'] == '524288 results, 0 wrong' and parts['transposed'] == parts['33'] == '131072 results, 0 wrong'
def mid(v): v = sorted(float(x.replace(',', '')) for x in v); assert len(v) == 3, v; return v[1]
T, G, B, TG = read('out/times.txt'), '512 x 256 x 1024', '4096 x 4096 x 4096', '512 x 1024 x 256'
t = lambda name, size: mid(re.findall(r'time \| ' + re.escape(f'{name}, {size}') + r' +\| +([\d.,]+) µs', T))
C = {}
for l in read('out/counts.txt').split('\n'): f = l.split(' | '); C[f[0]] = {x.split()[0]: float(x.split()[1]) for x in f[3:]}
c = lambda name, size, k: C[f'{name}, {size}'][{'xb': 'l1tex__m_xbar2l1tex_read_bytes', 'dr': 'dram__bytes_op_read', 'in': 'smsp__inst_executed', 'gl': 'smsp__inst_executed_op_global_ld', 'sh': 'smsp__inst_executed_op_shared_ld', 'wf': 'l1tex__data_pipe_lsu_wavefronts_mem_shared_op_ld', 'ws': 'l1tex__data_pipe_lsu_wavefronts_mem_shared_op_st'}[k]]
P1, P8, P16, P32, T8, T16, T32, P4 = 'plain 1 x 256', 'plain 8 x 8', 'plain 16 x 16', 'plain 32 x 32', 'tiles of 8', 'tiles of 16', 'tiles of 32', '4 x 4 per thread'
BAD, PAD, B16, P17, ST, XO = 'turned, tiles of 32', 'turned, tiles of 32, 33 places', 'turned, tiles of 16', 'turned, tiles of 16, 17 places', 'turned, tiles of 32, turned when stored', 'turned, shuffled'
LIM = 2 * 4096**3 / 121e12 * 1e6
V = {}
for k, n in {'plain': P16, 't16': T16, 'lib': 'cuBLAS', 'p1': P1, 'p8': P8, 'p32': P32, 't8': T8, 't32': T32, 'p4': P4}.items(): V[k + ' b'] = n0(t(n, B)); V[k + ' g'] = n1(t(n, G)); V['sh ' + k] = n0(100 * LIM / t(n, B))
for k, n in {'bad': BAD, 'pad': PAD, 'bad16': B16, 'pad16': P17, 'store': ST, 'xor': XO}.items(): V[k + ' b'] = n0(t(n, B))
V |= {'x lib': f'{t(P16, B) / t("cuBLAS", B):.0f}', 'x t16': n2(t(P16, B) / t(T16, B)), 'xb plain g': n0(c(P16, G, 'xb') / 1e6), 'pc t': n0(100 * (1 - t(T16, B) / t(P16, B))), 'pc in': n0(100 * (1 - c(T16, B, 'in') / c(P16, B, 'in')))}
for k, n in {'plain': P16, 't16': T16, 'p1': P1, 'p8': P8, 'p32': P32, 't8': T8, 't32': T32}.items():
    V['xb ' + k] = n1(c(n, B, 'xb') / 1e9); V['in ' + k] = n0(c(n, B, 'in') / 1e6); V['gl ' + k] = n0(c(n, B, 'gl') / 1e6); V['dr ' + k] = n0(c(n, B, 'dr') / 1e6)
    V[k + ' ms'] = n1(t(n, B) / 1e3); V['sp ' + k] = n1(c(n, B, 'xb') / 1e12 / (t(n, B) / 1e6))
V |= {'x xb': n1(c(P16, B, 'xb') / c(T16, B, 'xb')), 'x in': n1(c(P16, B, 'in') / c(T16, B, 'in')), 'x bank': n1(t(BAD, B) / t(PAD, B)), 'wf bad': n0(c(BAD, B, 'wf') / 1e6), 'wf pad': n0(c(PAD, B, 'wf') / 1e6), 'wf t32': n0(c(T32, B, 'wf') / 1e6)}
assert c(P16, B, 'gl') == 2 * 4096**3 / 32 == 16 * c(T16, B, 'gl') and abs(c(BAD, B, 'wf') / c(PAD, B, 'wf') - 8.5 / 1.5) < .02 and abs(c(PAD, B, 'wf') / c(T32, B, 'wf') - 1) < .01
E = read('out/exact.txt'); w = lambda n: [int(x) for x in re.search(re.escape(n) + r', 512 x 256 x 1024: wrong ([\d ]+) of 524288', E)[1].split()]
assert w('with both') == [0] * 5 and all('wrong 0 of' in l for l in E.split('\n') if 'barrier' not in l and 'both' not in l)
for k, n in {'no1': 'without the first barrier', 'no2': 'without the second barrier'}.items(): V[k] = f'{n0(min(w(n)))} to {n0(max(w(n)))}'
Y = read('out/torch.txt')
for s, S in (('g', G), ('b', B)):
    for k, n in (('plain', 'plain'), ('tiled', 'tiled'), ('torch', 'PyTorch')): V[f'py {k} {s}'] = (n1 if s == 'g' else n0)(mid(re.findall(re.escape(S) + rf' \| {n} \| ([\d.]+)', Y)))
D = read('out/data.txt'); V['data random'], V['data whole'] = (n0(mid(re.findall(n + r' numbers \| ([\d.]+)', D))) for n in ('random', 'whole'))
A = read('out/async.txt'); rows = {}
for g, k, x, a, b, d in re.findall(r'(\d+) blocks, (\d+) tiles each, (\d+) multiply-adds \| ordinary ([\d.]+) \| ahead ([\d.]+) \| results that differ (\d+)', A): assert d == '0'; rows.setdefault((int(g), int(k), int(x)), []).append((a, b))
V['async rows'] = ''.join(f'<tr><td>{g:,} ({g // 170} on each SM), {k:,} tiles each</td><td class="n">{x}</td><td class="n">{n0(mid([p[0] for p in v]))}</td><td class="n">{n0(mid([p[1] for p in v]))}</td></tr>' for (g, k, x), v in rows.items())
def table(size, tsize, div):
    out = ''
    for lab, n, s in [('plain, 1 × 256', P1, size), ('plain, 8 × 8', P8, size), ('plain, 16 × 16', P16, size), ('plain, 32 × 32', P32, size), ('tiles of 8', T8, size), ('tiles of 16', T16, size), ('tiles of 32', T32, size), ('4 × 4 results per thread', P4, size), ('B transposed, tiles of 16', B16, tsize), ('the same, 17 places', P17, tsize), ('B transposed, tiles of 32', BAD, tsize), ('the same, 33 places', PAD, tsize), ('transposed when stored', ST, tsize)]:
        q = n1 if size == G else n0; out += f'<tr><td>{lab}</td><td class="n">{q(t(n, s))}</td><td class="n">{n1(c(n, s, "xb") / div)}</td><td class="n">{n1(c(n, s, "gl") / 1e6)}</td><td class="n">{q(c(n, s, "in") / 1e6)}</td><td class="n">{q(c(n, s, "wf") / 1e6)}</td><td class="n">{q(c(n, s, "ws") / 1e6)}</td></tr>'
    return out
PS = {k: dict(l.split(' | ') for l in b.strip().split('\n')[1:]) for k, b in re.findall(r'== (\w)\n([\s\S]*?)(?=\n== |\Z)', read('out/per_step.txt'))}
for k in 'pt':
    p = {a: float(b) for a, b in PS[k].items()}; g = lambda a: p.get(a, 0.); V |= {f'ps {k} {n}': f'{v:g}' for n, v in dict(mul=g('multiply and add'), req=g('request to the caches'), four=g('read of shared memory, four numbers'), one=g('read of shared memory, one number'), rest=g('address with a whole row added') + g('loop and other addresses'), all=g('all')).items()}
    assert abs(g('all') * 4096**3 / 32 / 16 / c({'p': P16, 't': T16}[k], B, 'in') - 1) < .01                 # the machine code and the counter agree
assert (V['ps p all'], V['ps t all'], V['ps p rest'], V['ps t rest']) == ('78', '45.5', '30', '3.5') and PS['t']['barrier'] == '2' == PS['t']['write to shared memory'] and PS['p']['address with a whole row added'] == '16'
RU = [float(x) for x in re.findall(r'xbar2l1tex_read_bytes.sum +Kbyte +([\d.]+)', read('out/reuse.txt'))]; assert len(RU) == 4 and RU[1] == RU[3]; V |= {'ru ba': f'{RU[0]:.1f}', 'ru wa': f'{RU[2]:.2f}', 'ru wb': f'{RU[3]:.1f}'}
Z = read('out/l2_sizes.txt'); z = [tuple(map(int, x)) for x in re.findall(r'size \| (\d+) x (\d+) x (\d+)', Z)]; mb = [float(v) * {'M': 1, 'G': 1e3}[u] for u, v in re.findall(r'read\.sum +(\w)byte +([\d.]+)', Z)]; assert len(z) == len(mb) == 3 and 245 < mb[2] / (z[2][1] * z[2][2] * 4e-6) < 255
V['l2 rows'] = ''.join(f'<tr><td>{r:,} × {k:,} × {q:,}</td><td class="n">{n0(r * k * 4e-6)}</td><td class="n">{n0(k * q * 4e-6)}</td><td class="n">{n0(m)}</td></tr>' for (r, k, q), m in zip(z, mb))
V['all b'], V['all g'] = table(B, B, 1e9), table(G, TG, 1e6)
S = re.search(r"uses too much shared data \(0xc800 bytes, 0xc000 max\)", read('out/static_limit.txt')); assert S
OUT = {'plain': '$ nvcc -arch=sm_120 matmul_plain.cu -o matmul_plain\n$ ./matmul_plain\n' + parts['plain'], 'tiled': '$ nvcc -arch=sm_120 matmul_tiled.cu -o matmul_tiled\n$ ./matmul_tiled\n' + parts['tiled'], 'too_many': '$ ./too_many        # block(64, 64)\n' + read('out/too_many.txt'), 'static': read('out/static_limit.txt'), 'dynamic': read('out/dynamic.txt')}
FILES = {n: read(n) for n in ('matmul_plain.cu', 'matmul_tiled.cu', 'matmul_transposed.cu', 'dynamic.cu', 'kernels.h', 'async.cu')}
def kernel(q, w=False):
    f, k = q.split(':'); s = FILES[f]; m = re.search(r'(?:^//[^\n]*\n)*^(?:template <[^>]*> )?__global__ void ' + k + r'\([\s\S]*?^\}', s, re.M); assert m, q
    return ('// slow on purpose: W should be 33\n' + re.search(r'^const int W = 32;', s, re.M)[0] + '\n\n' if w else '') + m[0]
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        s = re.sub(r'@@OUT ([^@]+)@@', lambda k: e(OUT[k[1]]), s); s = re.sub(r'@@FILE ([^@]+)@@', lambda k: e(FILES[k[1]]), s)
        s = re.sub(r'@@KERNEL(W?) ([^@]+)@@', lambda k: e(kernel(k[2], bool(k[1]))), s); s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s); s = s.replace('@@READING@@', '33 min, plus 10 in closed asides'); sys.stdout.write(s)
else:
    L = {}
    for l in read('out/limits.txt').split('\n')[1:]: a, b, p, th, by, o, r = l.split(' | '); L[f'{b} {p}'] = L.get(f'{b} {p}', []) + [r]
    data = dict(ps={k: {n: float(V[f'ps {k} {n}']) for n in ('mul', 'req', 'four', 'one', 'rest', 'all')} for k in 'pt'}, us={'plain': t(P16, B), 'lib': t('cuBLAS', B)}, limit=round(LIM), rows=[[k, V[a], V[b], round(100 * y / x, 1)] for k, a, b, x, y in (('time, µs', 'plain b', 't16 b', t(P16, B), t(T16, B)), ('all instructions, million', 'in plain', 'in t16', c(P16, B, 'in'), c(T16, B, 'in')), ('GB from the L2 cache to L1', 'xb plain', 'xb t16', c(P16, B, 'xb'), c(T16, B, 'xb')))])
    open(H + '/../parts/50_js_sm_data.js', 'w').write('// written by src/lesson8/fill.py from the recorded runs; do not edit by hand\nwindow.SMD=' + json.dumps(data, separators=(',', ':'), ensure_ascii=False) + ';\n')
