"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_tc_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder), @@KERNEL file:name@@ (one function) and @@LOOP file:name@@ (the loop over the inner size) filled in. Stops if a run no longer supports a statement of the text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
starts = lambda n: re.split(r'^start \d\n', read(n), flags=re.M)[1:]
V, OUT = {}, {}; LEAST = 2 * 4096 ** 3 / 257e12 * 1e6; assert n0(LEAST) == '535'
# ---- the page's programs
one = read('out/one.txt'); assert 'Wrong: 128 of 128' in one and 'Wrong: 0 of 128' in one; OUT['one'] = '$ ./one_product\n' + one.replace('. Wrong', '.\n                    Wrong')
P = read('out/page.txt'); assert P.count(' 0 wrong') == 9; OUT['page'] = '$ ./matmul_tensor\n' + starts('out/page.txt')[0].strip(); pg = lambda k: mid(re.findall(rf'^{k} +(\d+) us', P, re.M)); V['e page'] = n0(pg('matmul_early'))
# ---- the ladder and the sizes: Z[size][kernel]
Z = {}
for f in ('ladder',):
    for s, k, t, d in re.findall(r'^(\d+ x \d+ x \d+) \| ([^|]+) \| ([\d.]+) us(?: \| largest difference from cuBLAS (\S+))?$', read(f'out/{f}.txt'), re.M):
        assert d in ('', '0'); Z.setdefault(f, {}).setdefault(s, {}).setdefault(k, []).append(t)
Z = {f: {s: {k: mid(t) for k, t in x.items()} for s, x in y.items()} for f, y in Z.items()}; L = Z['ladder']['4096 x 4096 x 4096']; TN, EA, CB = 'four reads first, ldmatrix', 'early', 'cuBLAS'
assert all(abs(L[a] / pg(b) - 1) < .02 for a, b in ((TN, 'matmul_tensor'), (EA, 'matmul_early'), (CB, 'cuBLAS'))) and all(x[CB] < min(x[EA], x[TN]) for y in Z.values() for x in y.values())
V |= {'t us': n0(L[TN]), 'e us': n0(L[EA]), 'b us': n0(L[CB]), 'one us': n0(L['one number each, plain']), 'ldm pc': n0(100 * (1 - L[TN] / L['four reads first, plain'])), 'ask pc': n0(100 * (1 - L['four reads first, plain'] / L['eight, plain']))}; V['eight pc'] = n0(100 * (1 - L['eight, plain'] / L['one number each, plain']))
# ---- counters and samples, in the order in which ladder.cu launches: cuBLAS first
def launches(n):
    out = []
    for l in read(n).split('\n'):
        if q := re.match(r' (smsp__pcsamp\S+|\S+?(?=\.(?:sum|avg|max)))\S* +(?:[A-Za-z%]+ )?([\d.,]+)$', l): out[-1][q[1].split('__')[1].replace('pcsamp_warps_issue_stalled_', '')] = float(q[2].replace(',', ''))
        elif re.match(r' [a-z]', l) and '(1' in l or re.match(r' [a-z].*\(\d+, \d+, \d+\)', l): out.append({})
    assert len(out) == 7, (n, len(out)); return dict(zip([CB, 'one number each, plain', 'eight, plain', 'four reads first, plain', 'eight, ldmatrix', TN, EA], out))
C, W = launches('out/counts.txt'), launches('out/stalls.txt'); I, A, E, B2 = 'inst_executed', 'cycles_active', 'cycles_elapsed', 'm_xbar2l1tex_read_bytes'
assert abs(C[TN][B2] / 2147483648 - 1) < .01; V |= {'l2': n2(C[TN][B2] / 1e9), 'wait t': n0(W[TN]['long_scoreboard']), 'wait e': n0(W[EA]['long_scoreboard'])}
rows = [('one number with each read', 'each lane picks its pairs, as in section 3', 'one number each, plain', ''), ('8 numbers with each read (<code>float4</code>), each stored before the next is asked for', 'the same', 'eight, plain', ''), ('all four reads asked for first, then stored', 'the same', 'four reads first, plain', ''), ('the same: <code>matmul_tensor</code>', '<code>ldmatrix</code>', TN, ' class=on'), ('asked for one turn earlier: <code>matmul_early</code>', '<code>ldmatrix</code>', EA, ''), ('cuBLAS', '', CB, '')]
V['ldm inst'] = n0(100 * (1 - C[TN][I] / C['four reads first, plain'][I]))
V['ladder rows'] = '\n'.join(f'<tr{c}><td>{n}</td><td>{n2_}</td><td class="n">{n0(L[k])}</td><td class="n">{n0(100 * LEAST / L[k])} %</td><td class="n">{n0(C[k][I] / 1e6)}</td></tr>' for n, n2_, k, c in rows)
assert 3.2 < L['one number each, plain'] / LEAST < 3.7 and .3 < 1 - C[TN][I] / C['four reads first, plain'][I] < .42
least_t = 33554432 / 680 * 32; idle = lambda k: 1 - C[k][A] / C[k][E]
V['tick rows'] = f'<tr><td>at least</td><td class="n">{n2(least_t / 1e6)}</td><td class="n">{n2(least_t / 1e6)}</td><td class="n">0 %</td></tr>\n' + '\n'.join(f'<tr{" class=on" if k == EA else ""}><td>{n}</td><td class="n">{n2(C[k][A] / 1e6)}</td><td class="n">{n2(C[k][E] / 1e6)}</td><td class="n">{n0(100 * idle(k))} %</td></tr>' for n, k in (('<code>matmul_tensor</code>', TN), ('<code>matmul_early</code>', EA), ('cuBLAS', CB)))
V['e act'] = n2(C[EA][A] / 1e6); assert n2(least_t / 1e6) == '1.58' and .2 < idle(EA) < .26 and C[EA][A] / C[CB][A] < 1.06 and C[EA][A] < C[TN][A]
SZ = [('ladder', f'{r} x {k} x {k}', b) for r, k, b in ((2048, 2048, 256), (3968, 4096, 992), (4096, 4096, 1024), (8192, 8192, 4096))]; Q = [(s, b, Z[f][s]) for f, s, b in SZ]
sz = lambda s: ' × '.join(f'{int(x):,}' for x in s.split(' x '))
V['size rows'] = '\n'.join(f'<tr{" class=on" if b == 1024 else ""}><td style="white-space:nowrap">{sz(s)}</td><td class="n">{n0(b)}</td><td class="n">{b / 340:.2f}</td><td class="n">{n0(z[EA])}</td><td class="n">{n0(z[CB])}</td><td class="n">{n0(100 * (z[EA] / z[CB] - 1))} %</td></tr>' for s, b, z in Q)
bd = read('out/build.txt'); assert re.findall(r"\d+matmul_(\w+?)PK[^']*'\nUsed (\d+)", bd) == [('early', '190'), ('tensor', '168')]
z7 = Z['ladder']['2688 x 4096 x 4096']; r = {b: z[EA] / z[CB] - 1 for _, b, z in Q}; assert max(r, key=r.get) == 1024 and all(v < .09 for b, v in r.items() if b != 1024); V |= {'far 8k': n0(100 * r[4096]), 'less pc': n0(100 * (1 - Q[1][2][EA] / Q[2][2][EA])), 'early 21': n0(100 * (1 - z7[EA] / z7[TN])), 't 2688': n0(z7[TN]), 'e 2688': n0(z7[EA])}
g = Z['ladder']['512 x 256 x 1024']; V |= {'gpt e': n1(g[EA]), 'gpt b': n1(g[CB])}
# ---- the last round, smaller blocks, the library's units on the GPT's layer, its LDGSTS
LR = read('out/last.txt'); assert LR.count('all results equal to cuBLAS') == 6 and 'WRONG' not in LR; la = {(int(w), int(k)): mid(re.findall(rf'^128 x {w} results \| {k} thread blocks \| ([\d.]+) us', LR, re.M)) for w, k in ((128, 680), (128, 1020), (128, 1021), (128, 1024), (64, 2048))}
V['last rows'] = '\n'.join(f'<tr{" class=on" if k == 1021 else ""}><td class="n">{n0(k)}</td><td class="n">{r_}</td><td class="n">{n0(la[128, k])}</td></tr>' for k, r_ in ((1020, '3 full ones'), (1021, '3, and 1 thread block'), (1024, '3, and 4 thread blocks')))
lc = [float(x.replace(',', '')) for x in re.findall(r'cycles_\w+\.\w+ cycle ([\d,.]+)', read('out/last_counts.txt'))]; q = re.findall(r'nvjet.*\((\d+), (\d+), (\d+)\)x', read('out/last_counts.txt'))[-1]; assert len(lc) == 8 and int(q[0]) * int(q[1]) * int(q[2]) == 128, q; ba, be, sa, se = lc[2:6]; V |= {'last one': n0(la[128, 1021] - la[128, 1020]), 'small us': n0(la[64, 2048]), 'big act': n2(ba / 1e6), 'small act': n2(sa / 1e6), 'big idle': n0(100 * (1 - ba / be)), 'small idle': n0(100 * (1 - sa / se))}
assert la[128, 1021] - la[128, 1020] > 5 * abs(la[128, 1024] - la[128, 1021]) and la[64, 2048] > .98 * la[128, 1024] and 1.01 < la[128, 1024] / L[EA] < 1.045
V |= {'blas work': n0(100 * (C[CB][A] / least_t - 1)), 'blas idle': n0(100 * idle(CB))}; assert 1.02 < L[CB] / LEAST / (C[CB][E] / least_t) < 1.07
V['gpt f'] = n1(mid(re.findall(r'cuBLAS in 32 bits \| ([\d.]+) us', read('out/ladder.txt')))); assert float(V['gpt f']) > 1.5 * g[CB] and 15.2 < g[EA] < 17
ws = {k: sum(v for n, v in W[k].items() if n != 'branch_resolving') for k in W}; assert W[EA]['long_scoreboard'] < .01 * ws[EA]
al = {k: mid(re.findall(rf'^128 x 128 results \| {k} thread blocks \| ([\d.]+) us', LR, re.M)) for k in (1, 340)}
V |= {'wait ta': n0(ws[TN]), 'wait tp': n0(100 * W[TN]['long_scoreboard'] / ws[TN]), 'alone': n0(al[1]), 'full round': n0(al[340]), 'work less': n0(100 * (1 - C[EA][A] / C[TN][A])), 'launch less': n0(100 * (1 - C[EA][E] / C[TN][E])), 'blas act': n2(C[CB][A] / 1e6), 'blas act3': f'{C[CB][A] / 1e6:.3f}', 'blas far': n0(100 * (L[CB] / LEAST - 1))}
V['last one'] = n0(round(la[128, 1021]) - round(la[128, 1020])); V['ldgsts'] = re.search(r'ldgsts\.sum inst ([\d,]+)', read('out/ldgsts.txt'))[1]
V['round rows'] = '\n'.join(f'<tr><td class="n">{int(s.split(" ")[0]):,}</td><td class="n">{n0(int(s.split(" ")[0]) / 4)}</td><td class="n">{int(s.split(" ")[0]) / 1360:.2f}</td>' + ''.join(f'<td class="n">{n0(z[k])}</td>' for k in (TN, EA, CB)) + '</tr>' for s, z in sorted(Z['ladder'].items(), key=lambda x: int(x[0].split()[0])) if s.endswith(' 4096 x 4096'))
V['adv counts'] = '\n'.join(f'<tr><td>{n}</td><td class="n">{n0(L[k])}</td><td class="n">{n2(C[k][B2] / 1e9)}</td><td class="n">{n1(C[k]["inst_executed_op_global_ld"] / 1e6) if k != CB else "–"}</td><td class="n">{n1(C[k]["inst_executed_op_shared_ld"] / 1e6)}</td><td class="n">{n0(C[k][I] / 1e6)}</td><td class="n">{n0(C[k]["issue_active"])} %</td><td class="n">{n0(W[k]["long_scoreboard"])}</td><td class="n">{n0(W[k]["math_pipe_throttle"])}</td></tr>' for n, k in (('one number with each read', 'one number each, plain'), ('8 with each read, each stored before the next is asked for', 'eight, plain'), ('8 with each read, all four asked for first', 'four reads first, plain'), ('as row 2, with ldmatrix', 'eight, ldmatrix'), ('as row 3, with ldmatrix: matmul_tensor', TN), ('matmul_early', EA), ('cuBLAS', CB)))
assert W[EA]['long_scoreboard'] < .1 * W[TN]['long_scoreboard']; V |= {'eight': n0(L['eight, plain']), 'plain9': n0(L['four reads first, plain'])}
# ---- types
T = read('out/types.txt'); pk = {k: mid(t) for k in ('bfloat16, sums 32 bits', 'float16, sums 32 bits', 'float16, sums 16 bits', 'TF32, sums 32 bits', 'FP8, sums 32 bits', 'int8, sums 32 bits') for t in [re.findall(rf'peak \| {k} \|.*\| ([\d.]+) million million', T)]}; b0 = pk['bfloat16, sums 32 bits']
TR = [('TF32', '16, 8, 8', 1024, 'TF32, sums 32 bits'), ('float16', '16, 8, 16', 2048, 'float16, sums 32 bits'), ('bfloat16', '16, 8, 16', 2048, 'bfloat16, sums 32 bits'), ('FP8', '16, 8, 32', 4096, 'FP8, sums 32 bits')]
V['type rows'] = '\n'.join(f'<tr{" class=on" if n == "bfloat16" else ""}><td>{n}</td><td class="n">{s}</td><td class="n">{m:,}</td><td class="n">{pk[k] / b0:.1f} ×</td></tr>' for n, s, m, k in TR); assert [round(pk[k] / b0, 2) for *_, k in TR] == [.5, 1, 1, 2]
V['adv types'] = '\n'.join(f'<tr><td>{n}</td><td><code>{i}</code></td><td>{h}</td><td class="n">{m:,}</td><td class="n">{n0(pk[k])}</td></tr>' for n, i, h, m, k in (('TF32, sums float32', 'm16n8k8 ... f32.tf32.tf32.f32', 'HMMA.1688.F32.TF32', 1024, 'TF32, sums 32 bits'), ('float16, sums float32', 'm16n8k16 ... f32.f16.f16.f32', 'HMMA.16816.F32', 2048, 'float16, sums 32 bits'), ('bfloat16, sums float32', 'm16n8k16 ... f32.bf16.bf16.f32', 'HMMA.16816.F32.BF16', 2048, 'bfloat16, sums 32 bits'), ('float16, sums float16', 'm16n8k16 ... f16.f16.f16.f16', 'HMMA.16816.F16', 2048, 'float16, sums 16 bits'), ('FP8, sums float32', 'm16n8k32 ... f32.e4m3.e4m3.f32', 'QMMA.16832.F32.E4M3.E4M3', 4096, 'FP8, sums 32 bits'), ('int8, sums int32', 'm16n8k32 ... s32.s8.s8.s32', 'IMMA.16832.S8.S8', 4096, 'int8, sums 32 bits')))
assert abs(pk['float16, sums 16 bits'] / b0 - 2) < .02 and abs(pk['int8, sums 32 bits'] / b0 - 4) < .04; V['pk'] = n0(b0)
q = re.search(r'1\.0019 becomes (\S+) .* of (\d+) numbers (\d+) were cut', T); assert q[1] == '1.000977' and q[2] == q[3] == '1048576'; V['tf'] = q[1]
S = {(a, i, b): (e, r) for a, i, b, e, r in re.findall(r'^sums \| (.+?), inner (\d+) \| (\d+) bits \| first result \S+, right (?:\S+) \| usual error (\S+) .* results about (\S+)$', T, re.M)}
for w in ('mean -0.024 | too small 128 of 128', '49152 | 16 bits | first result 32768.0000, right 49152.0000'): assert w in T, w
q = re.findall(r'from 0 to 1, inner 4096 \| a float32 loop.*?usual error (\S+)', T); V['loop err'] = f'{mid(q):.4f}'
f = lambda x: '0' if float(x) == 0 else n0(float(x)) if float(x) > 9 else re.sub(r'\.?0+$', '', f'{float(x):.6f}')
V['sum rows'] = '\n'.join(f'<tr><td>{n}</td><td class="n">{w}</td><td class="n">{f(S[a, i, "32"][0])}</td><td class="n">{x or f(S[a, i, "16"][0])}</td></tr>' for n, a, i, w, x in (('from −1 to 1, inner size 4,096', 'numbers from -1 to 1', '4096', 'about 17 in size', ''), ('from 0 to 1, inner size 4,096', 'numbers from 0 to 1', '4096', 'about 1,028', ''), ('only ones, inner size 49,152', 'only ones', '49152', '49,152', '16,384')))
# ---- clock, ticks of one instruction, machine code, errors
K = {n: (int(m), int(w)) for n, m, w in re.findall(r'^(.+?) \| (\d+) MHz .*?\| (\d+) W', read('out/clock.txt'), re.M)}; V |= {'clk peak': n0(K['only products, values 1'][0]), 'clk early': n0(K['matmul_early'][0]), 'clk blas': n0(K['cuBLAS'][0])}; assert K['only products, values 1'][0] > K['matmul_early'][0] > K['cuBLAS'][0]
V['clock rows'] = '\n'.join(f'<tr><td>{a}</td><td class="n">{n0(K[k][0])}</td><td class="n">{K[k][1]}</td></tr>' for a, k in (('only products, no memory', 'only products, values 1'), ('<code>matmul_tensor</code>', 'matmul_tensor'), ('<code>matmul_early</code>', 'matmul_early'), ('cuBLAS', 'cuBLAS')))
tk = [float(x.replace(',', '')) for x in re.findall(r'sm__cycles_active\.avg cycle ([\d,.]+)', read('out/ticks.txt'))]; t1 = tk[0] / (5440 * 8 * 4096 * 8 / 680); assert 31.5 < t1 < 33; V['ticks'] = f'{t1:.1f}'
V['hmma'] = re.search(r'HMMA\S+ [^;]*;', read('out/sass.txt'))[0]; V['ffma'] = re.search(r'FFMA\S* [^;]*;', read('out/ffma.txt'))[0]
V['blas long'] = n0(float(re.search(r'^cuBLAS \|.*?([\d.]+) us', read('out/clock.txt'), re.M)[1]))
er = re.split('WHAT=[23]', read('out/errors.txt')); cut = lambda s: re.sub(r'ptxas \S+ line \d+; ', 'ptxas ... ', next(l for l in s.split('\n') if 'error' in l.lower())); V['bad name'], V['no wgmma'], V['no tcgen'] = map(cut, er); assert 'wgmma' in V['no wgmma'] and 'tcgen05' in V['no tcgen']
Y = read('out/listings.txt') if os.path.exists(f'{H}/out/listings.txt') else ''; q = re.search(r'Your turn 2.*?Wrong: 128 of 128.*?Wrong: (\d+) of', Y); V['swap'] = q[1] if q else '000'
q = re.search(r'Your turn 3.*?matmul_early +(\d+) us', Y); V['e 3968'] = q[1] if q else '000'; V['e 3968 pc'] = n0(100 * (1 - int(q[1]) / pg('matmul_early'))) + ' % less' if q else '000'
FILES = {n: read(n) for n in ('one_product.cu', 'matmul_tensor.cu')}
def kernel(q): fi, k = q.split(':'); m = re.search(r'^__(?:global|device)__ \w+ ' + k + r'\([\s\S]*?^\}', FILES[fi], re.M); assert m, q; return m[0]
def cutout(q): return '\n'.join(l for l in kernel('one_product.cu:as_one_would_guess').split('\n') if '[lane *' in l)
def part(k):   # the loop of matmul_tensor in the five steps of section 5
    s = loop('matmul_tensor.cu:matmul_tensor'); at = [0, s.index('    for (int j = 0; j < 2; j++) {   '), s.index('    unsigned x'), s.index('    #pragma unroll'), s.rindex('    __syncthreads();'), len(s)]; assert at == sorted(at); return s[at[int(k)]:at[int(k) + 1]].rstrip('\n')
def loop(q): return re.search(r'^  for \(int first[\s\S]*?^  \}', kernel(q), re.M)[0]
if len(sys.argv) > 1:
    for fn_ in sys.argv[1:]:
        s = open(fn_).read(); e = lambda x: html.escape(x, quote=False)
        for t, fn in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('KERNEL', kernel), ('LOOP', loop), ('PART', part), ('CUT', cutout)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda k: e(fn(k[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]] if '<' in V[k[1]] else e(V[k[1]]), s).replace('class=on>', 'class="on">'); sys.stdout.write(s.replace('@@READING@@', '33 min, plus 16 in closed asides.'))
else:
    data = dict(us={'one': L['one number each, plain'], 'plain': L['four reads first, plain'], 'ldm': L[TN], 'early': L[EA], 'blas': L[CB]}, act={'early': C[EA][A] / 1e6, 'blas': C[CB][A] / 1e6, 'ldm': C[TN][A] / 1e6}, all={'early': C[EA][E] / 1e6, 'blas': C[CB][E] / 1e6, 'ldm': C[TN][E] / 1e6})
    open(H + '/../parts/50_js_tc_data.js', 'w').write('// written by src/lesson15/fill.py from the recorded runs; do not edit by hand\nwindow.TCD=' + json.dumps(data, separators=(',', ':')) + ';\n')
