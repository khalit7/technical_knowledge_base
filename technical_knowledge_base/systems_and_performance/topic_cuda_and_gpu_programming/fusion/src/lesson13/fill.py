"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_fu_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder), @@KERNEL file:name@@ (one kernel) and @@FUNC file:name@@ (one helper function, with its comment) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
starts = lambda n: dict(enumerate(re.split(r'^start \d\n', read(n), flags=re.M)[1:]))
V, OUT, T = {}, {}, 1.70
MB = 134217728 * 4 / 1e6; HALF = MB * 288 / 512                             # one trip of the large table; the pieces with a visible score (288 of 512 in a window)
HAND = {'scale': (MB, MB), 'mask': (HALF, MB), 'softmax': (MB, MB), 'joined': (HALF, MB)}; lim = {k: sum(v) / T for k, v in HAND.items()}
assert [n0(x) for x in lim.values()] == ['632', '493', '632', '493'] and n0(sum(lim[k] for k in ('scale', 'mask', 'softmax'))) == '1,757'

# ---- the page's program
P = read('out/page.txt'); us = {k: mid(re.findall(rf'^{k} +(\d+) us', P, re.M)) for k in ('scale', 'mask', 'softmax', 'all three', 'joined')}; us['three'] = us.pop('all three')
assert P.count('wrong: 0 with three kernels, 0 with one') == P.count('not exactly alike: 0 of 134217728') == 3
V |= {f'us {k}': n0(v) for k, v in us.items()} | {f'sh {k}': n0(100 * lim[k] / us[k]) for k in lim} | {'x': n1(us['three'] / us['joined']), 'sh chain': n0(100 * lim['joined'] / us['three'])}
last = starts('out/page.txt')[0].strip().split('\n')[-2:]; OUT['answers'] = '$ ./fusion\n' + '\n'.join(last)
ck = read('out/check.txt'); d = [float(x) for x in re.findall(r'from 64 bit ([\d.e+-]+)', ck)]; assert len(d) == 27 == ck.count('unlike the three kernels 0 of') == ck.count('past the end untouched') and '0 errors' in read('out/memory.txt'); V['ck most'] = f'{max(d) * 1e7:.1f} × 10<sup>−7</sup>'
D = read('out/digit.txt'); a, b = map(int, re.search(r'(\d+) of (\d+) differ', D).groups()); V['dg pc'] = n0(100 * a / b); OUT['digit'] = '\n'.join(('$ ' + l + ' last_digit.cu -o last_digit; ./last_digit').replace('  ', ' ') if l.startswith('nvcc') else l for l in D.split('\n')); assert '\n0 of 1048576 differ' in D

# ---- the counters
U = {'byte': 1, 'Kbyte': 1e3, 'Mbyte': 1e6, 'Gbyte': 1e9, 'inst': 1}
def counters(text):
    out = []
    for l in text.split('\n'):
        if m := re.match(r' (\w+) \(\d+, 1, 1\)x', l): out.append((m[1], {}))
        elif m := re.match(r' (\S+)\.sum (\w+) ([\d.,]+)', l): out[-1][1][m[1].split('__')[1]] = float(m[3].replace(',', '')) * U[m[2]]
    return out
C = counters(read('out/counts.txt')); assert len(C) % 8 == 0; per = [dict(C[i:i + 8]) for i in range(0, len(C), 8)]
small, big = per[0], per[-1]; R, W, I = 'bytes_op_read', 'bytes_op_write', 'inst_executed'
for k in HAND: V[f'rd {k}'], V[f'wr {k}'] = n0(big[k][R] / 1e6), n0(big[k][W] / 1e6); assert abs(big[k][R] / 1e6 / HAND[k][0] - 1) < .01
tot = lambda s, q: sum(s[k][q] for k in ('scale', 'mask', 'softmax')); V['rd three'], V['wr three'] = n0(tot(big, R) / 1e6), n0(tot(big, W) / 1e6); V['in pc'] = n0(100 * (1 - big['joined'][I] / tot(big, I)))
V['adv counts'] = ''.join(f'<tr{" class=on" if k == "joined" else ""}><td>{k}</td><td class="n">{g(small, R) / 1e6:.2f}</td><td class="n">{n0(g(big, R) / 1e6)}</td><td class="n">{g(small, I) / 1e6:.2f}</td><td class="n">{n1(g(big, I) / 1e6)}</td></tr>' for k, g in [(k, (lambda k: lambda s, q: s[k][q])(k)) for k in ('scale', 'mask', 'softmax')] + [('all three', tot), ('joined', lambda s, q: s['joined'][q])])
w = counters(read('out/warm.txt')); f = lambda q: (q[R] + q[W]) / 1e6; j = [f(q) for k, q in w if k == 'joined']; s = [f(q) for k, q in w if k != 'joined']; assert j[-1] < .1 and len(s) == 12; V['warm three'] = n0(sum(s[-3:]))

# ---- the sizes
Z = {}
for r, *x in re.findall(r'^(\d+) rows \| three ([\d.]+) \| one ([\d.]+) \| nothing, three times ([\d.]+) \| nothing, once ([\d.]+)', read('out/sizes.txt'), re.M): Z.setdefault(int(r), []).append(x)
Z = {r: [mid(c) for c in zip(*v)] for r, v in Z.items()}; q = lambda x: n0(x) if x >= 100 else n1(x)
V['size rows'] = '\n'.join(f'<tr{" class=on" if r in (2048, 2097152) else ""}><td class="n">{r:,}</td><td class="n">{r * 256 / 1e6:,.1f}</td><td class="n">{q(z[0])}</td><td class="n">{q(z[1])}</td><td class="n">{z[0] / z[1]:.1f}</td></tr>' for r, z in Z.items() if r not in (16384, 524288))
V['size none'] = '\n'.join(f'<tr><td class="n">{r:,}</td><td class="n">{q(z[2])}</td><td class="n">{q(z[3])}</td></tr>' for r, z in Z.items() if r not in (16384, 524288))
for r, z in Z.items(): V |= {f's3 {r}': q(z[0]), f's1 {r}': q(z[1]), f'n3 {r}': q(z[2]), f'n1 {r}': q(z[3]), f'sx {r}': n1(z[0] / z[1])}

# ---- the total that all need, the result with two users, long rows, chains, PyTorch
wh = read('out/whole.txt'); o = starts('out/whole.txt')[0].strip(); assert wh.count(' 0 of 1048576 wrong') == 3 == wh.count('1048320 of 1048576 wrong'); OUT['whole'] = '$ nvcc -arch=sm_120 whole_sum.cu -o whole_sum\n$ ./whole_sum\n' + o
TW = {}
for st, n, t, e in re.findall(r'^(\d+) steps \| (.+?) \| (\d+) \| .* ([\d.e+-]+)$', read('out/twice.txt'), re.M): TW.setdefault((st, n), []).append(t); assert float(e) == 0
tw = {k: mid(v) for k, v in TW.items()}
for k, n in (('three', 'three kernels'), ('both', 'joined into both'), ('first', 'written, and joined to the first'), ('all', 'all in one')): V[f'tw {k} h'], V[f'tw {k} c'] = n0(tw['1024', n]), n0(tw['0', n])
V['tw work'] = n0(mid(re.findall(r'^alone \| work \| (\d+)', read('out/twice.txt'), re.M)))
LG = {}
for c, *t in re.findall(r'^rows of (\d+) \| three (\d+) \| joined, kept in registers (\d+) \| joined, read again (\d+)', read('out/long_rows.txt' if os.path.exists(f'{H}/out/long_rows.txt') else 'out/long.txt'), re.M): LG.setdefault(int(c), []).append(t)
lg = {c: [mid(x) for x in zip(*v)] for c, v in LG.items()}; B = {}
for l in read('out/long_build.txt').split('\n'):
    c, x = l.split(' | ', 1)
    if 'entry function' in x: m = re.search(r'joined_(hold|again)', x); cur = (int(c), m[1] if m else 'other'); B.setdefault(cur, {})
    if m := re.search(r'Used (\d+) registers', x): B[cur]['r'] = int(m[1])
    if m := re.search(r'(\d+) bytes stack frame', x): B[cur]['s'] = int(m[1])
assert [B[c, 'hold']['r'] for c in lg] == [19, 48, 168, 255, 255] and [B[c, 'hold']['s'] for c in lg] == [0, 0, 0, 128, 2360]
V['long rows'] = '\n'.join(f'<tr><td class="n">{c:,}</td><td class="n">{B[c, "hold"]["r"]}{" and spill" if B[c, "hold"].get("s") else ""}</td>' + ''.join(f'<td class="n">{n0(x)}</td>' for x in t[1:]) + '</tr>' for c, t in lg.items()); V['lg x'] = n1(lg[16384][1] / lg[64][1]); V['lg y'] = n1(lg[16384][1] / lg[16384][2])
LC = dict((int(a), dict(counters(b))) for a, b in re.findall(r'^rows of (\d+)\n((?: .*\n?)+)', read('out/long_counts.txt'), re.M)); LD = 't_bytes_pipe_lsu_mem_local_op_ld'; assert set(LC) == set(lg) and LC[4096]['joined_hold'][LD] == 0 and LC[8192]['joined_hold'][LD + '_lookup_miss'] < .03 * LC[8192]['joined_hold'][LD]
V |= {'lc miss': n0(LC[16384]['joined_hold'][LD + '_lookup_miss'] / 1e6), 'lc wr': n0(LC[16384]['joined_hold'][W] / 1e6)} | {f'lc a{c}': n0(LC[c]['joined_again'][R] / 1e6) for c in LC}
TM = read('out/torch_more.txt'); V['py rd'] = n0(float(re.search(r'bytes_op_read\.sum Mbyte ([\d.]+)', TM)[1])); sd = {a: len([k for k in b.split(' ; ') if 'Memset' not in k]) for a, b in re.findall(r'^(is_causal=True|attn_mask|math, is_causal=True) \| \d+ \| (.*)$', TM, re.M)}; assert sd['is_causal=True'] == 1 and sd['attn_mask'] == 5; V['sd mask'], V['sd math'] = 'four', str(sd['math, is_causal=True'])
V['adv long'] = '\n'.join(f'<tr><td class="n">{c:,}</td><td class="n">{B[c, "hold"]["r"]}</td><td class="n">{B[c, "hold"].get("s", 0):,}</td><td class="n">{B[c, "again"]["r"]}</td></tr>' for c in lg)
CH = {}
for n, k, *t in re.findall(r'^(\d+) numbers, (\d) kernels \| apart ([\d.]+) \| joined ([\d.]+) \| joined, all written ([\d.]+)', read('out/chain.txt'), re.M): CH.setdefault((int(n), int(k)), []).append(t)
ch = {k: [mid(x) for x in zip(*v)] for k, v in CH.items()}; g = ch[268435456, 6]; V |= {'ch apart': n0(g[0]), 'ch one': n0(g[1]), 'ch keep': n0(g[2]), 'ch xk': n1(g[0] / g[2]), 'ch xo': n1(g[0] / g[1])}
V['adv chain'] = '\n'.join(f'<tr><td class="n">{n:,}</td><td class="n">{k}</td>' + ''.join(f'<td class="n">{q(x)}</td>' for x in t) + '</tr>' for (n, k), t in ch.items())
Y = read('out/torch.txt')
for s, r in (('g', 2048), ('b', 2097152)):
    f = n1 if s == 'g' else n0
    for k, n in (('line', 'line by line'), ('comp', 'compiled'), ('ours', 'our kernel'), ('mul', 'x \\* 0.125'), ('fill', 'masked_fill'), ('soft', 'softmax')): V[f'py {k} {s}'] = f(mid(re.findall(rf'^{r} rows \|(?!.*(?:largest|kernels,)).*?\b{n} ([\d.]+)', Y, re.M)))
FILES = {n: read(n) for n in ('fusion.cu', 'whole_sum.cu', 'long_rows.cu')}
def kernel(q):
    f, k = q.split(':'); s = FILES[f]; m = re.search(r'(?:^//[^\n]*\n)?^__global__ void ' + k + r'\([\s\S]*?^\}', s, re.M); assert m, q; return m[0]
def func(q):
    f, k = q.split(':'); m = re.search(r'^//[^\n]*\n__device__ float ' + k + r'\([\s\S]*?^\}', FILES[f], re.M); assert m, q; return m[0]
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        for t, fn in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('KERNEL', kernel), ('FUNC', func)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda k: e(fn(k[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s).replace('class=on>', 'class="on">'); sys.stdout.write(s.replace('@@READING@@', '33 min, plus 11 in closed asides.'))
else:
    data = dict(us=us, lim={k: round(v) for k, v in lim.items()}, sizes={r: z for r, z in Z.items()}, tw={k: tw['1024', n] for k, n in (('three', 'three kernels'), ('both', 'joined into both'), ('all', 'all in one'))}, long=lg, chain=[[*k, *v] for k, v in ch.items()], py={k: float(V[f'py {k} b'].replace(',', '')) for k in ('line', 'comp', 'ours', 'mul', 'fill', 'soft')})
    open(H + '/../parts/50_js_fu_data.js', 'w').write('// written by src/lesson13/fill.py from the recorded runs; do not edit by hand\nwindow.FUD=' + json.dumps(data, separators=(',', ':'), ensure_ascii=False) + ';\n')
