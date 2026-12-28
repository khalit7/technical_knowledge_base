"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_tt_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder), @@DEF file.py:name@@ (one Python kernel) and @@FUNC file.cu:name@@ (one CUDA kernel) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'; auto = lambda x: n0(x) if x >= 100 else n1(x)
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
sci = lambda s: (lambda a, b: f'{a} × 10<sup>−{int(b)}</sup>')(*s.split('e-'))
V, OUT = {}, {}; LIM = 2097152 * 64 * 4 * 2 / 1.7e6; assert n0(LIM) == '632'

# ---- the page's programs, and the checks
P = dict(re.findall(r'^== (\w+)\n([\s\S]*?)(?=^== |\Z)', read('out/page.txt') + '\n', re.M)); assert set(P) == {'square', 'ten_numbers', 'softmax', 'matmul'}
OUT['square'] = '$ python square.py\n' + P['square'].strip(); assert 'wrong: 0 of 1000' in P['square']
q = P['ten_numbers'].strip().split('\n'); OUT['ten'] = '$ python ten_numbers.py\n' + '\n'.join(q); assert q[1] == q[4] and q[2].endswith('[7.0, 7.0]') and q[5].endswith('[0.0, 0.0]')
OUT['matmul'] = '$ python matmul.py\n' + P['matmul'].strip()
far = re.findall(r'largest difference from 64 bits ([\d.e-]+)', P['softmax']); V['far1'], V['far8'] = map(sci, far)
re_ = re.findall(r'largest relative error ([\d.e+-]+)', P['matmul']); V |= {'re torch': sci(re_[0]), 're tf': sci(re_[1]), 'relx': n0(round(float(re_[1]) / float(re_[0]), -2))}
C = read('out/checks.txt'); assert 'wrong or past the end 0' in C and C.count('written past the end 0') == 2 and 'unlike PyTorch 0 0' in C
V['err5'] = re.search(r'^tile of 5: (.*)$', C, re.M)[1]; V['oor'] = html.escape(re.search(r'^tiles of 128 x 64 x 128 in float32: (.*)$', C, re.M)[1], quote=False)
s = re.search(r'^tile of 32 for rows of 64: no error \| row 4 begins (\[.*?\]) in place of (\[.*?\]) \| places 32 to 63 never written: True \| the sum of the first 32: ([\d.]+)', C, re.M); V['short'] = f'row 4 begins      {s[1]}\nit should begin   {s[2]}\nsum of the first 32 results: {s[3]}'
c = re.search(r'^0\.7 times 1 through tl\.dot: ([\d.]+), float32 holds ([\d.]+)', C, re.M); V['cut'] = f'0.7 in float32       {c[2]}\n0.7 through tl.dot   {c[1]}'; assert (c[1], c[2]) == ('0.6997070312', '0.6999999881')

# ---- the times
T = {}
for a, b, t in re.findall(r'^(.+?) \| (.+?) \| ([\d.]+)$', read('out/times.txt'), re.M): T.setdefault((a, b), []).append(t)
T = {k: mid(v) for k, v in T.items()}
for s, r in (('sb', 2097152), ('ss', 2048)):
    f = n0 if s == 'sb' else n1
    for k, n in (('cuda', 'CUDA'), ('torch', 'PyTorch'), *((q, f'Triton, {q} row{"s" if q > 1 else ""}') for q in (1, 2, 4, 8, 16, 32, 64))):
        t = T[f'softmax {r}', n]; V[f'{s} {k}'] = f(t)
        if s == 'sb': V[f'sh {k}'] = n0(100 * LIM / t)
V['slow1'] = n1(T['softmax 2097152', 'Triton, 1 row'] / T['softmax 2097152', 'CUDA']); V['none'] = n0(T['nothing', '2097152 programs']); V['sq nomask'] = n0(T['square 268435456', 'Triton, tile 256, no mask'])
V['rows table'] = '\n'.join(f'<tr{" class=on" if q == 8 else ""}><td class="n">{q}</td><td class="n">{2097152 // q:,}</td><td class="n">{n0(2097152 / q / 2180)}</td><td class="n">{V[f"sb {q}"]}</td></tr>' for q in (1, 2, 4, 8, 64))
for k, n in (('cuda', 'CUDA'), ('torch', 'PyTorch'), ('256', 'Triton, tile 256')): V[f'sq {k}'] = n0(T['square 268435456', n])
MM = {}
for a, n, t, e in re.findall(r'^(matmul .+?) \| (.+?) \| ([\d.]+) \| ([\d.e+-]+)$', read('out/times.txt'), re.M): MM.setdefault((a, n), []).append((t, e))
mm = {k: (mid([x[0] for x in v]), v[0][1]) for k, v in MM.items()}; b = 'matmul 4096 x 4096 x 4096'
V['mm table'] = '\n'.join(f'<tr{" class=on" if on else ""}><td>{num}</td><td>{who}</td><td class="n">{lim}</td><td class="n">{n0(mm[b, k][0])}</td><td class="n">{sci(mm[b, k][1])}</td></tr>' for num, who, lim, k, on in (
    ('float32', 'PyTorch', '1,136', 'PyTorch, float32', 0), ('float32', 'Triton, cut to TF32', '1,070', 'Triton, float32, default', 1), ('float32', 'Triton, <code>"ieee"</code>', '1,136', 'Triton, float32, ieee', 0), ('float16', 'PyTorch', '535', 'PyTorch, float16', 0), ('float16', 'Triton', '535', 'Triton, float16, default', 0)))
V['x3 t'] = n0(mm[b, 'Triton, float32, tf32x3'][0]); V['x3 e'] = sci(mm[b, 'Triton, float32, tf32x3'][1])
V['ieee x'] = n1(mm[b, 'Triton, float32, ieee'][0] / mm[b, 'Triton, float32, default'][0])
V['f16 gap'] = n0(100 * mm[b, 'Triton, float16, default'][0] / mm[b, 'PyTorch, float16'][0] - 100); assert abs(mm[b, 'Triton, float32, ieee'][0] / mm[b, 'Triton, float32, default'][0] - 2) < .05
for k, n in (('wl tf', 'default'), ('wl ieee', 'ieee')): V[k] = n1(mm['matmul 512 x 256 x 1024', f'Triton, float32, {n}'][0])
Q = {}; lo = read('out/loops.txt')
for a, k, t in re.findall(r'^turns, (.+?) \| (.+?) \| ([\d.]+) \| off 0\.0$', lo, re.M): Q.setdefault((a, k), []).append(t)
Q = {k: mid(v) for k, v in Q.items()}; S1 = '1 in 1024 has 10000'
V['turns table'] = '\n'.join(f'<tr{" class=on" if k == "Triton, tile 1024, 4 warps" else ""}><td>{n}</td><td class="n">{n0(Q["all 100", k])}</td><td class="n">{n0(Q[S1, k])}</td></tr>' for k, n in (('CUDA, 256', 'CUDA C++, 256 threads in a thread block'), ('Triton, tile 1024, 4 warps', 'Triton, tile of 1,024'), ('Triton, tile 256, 4 warps', 'Triton, tile of 256'), ('Triton, tile 32, 1 warps', 'Triton, tile of 32, one warp')))
V |= {f'tu {k}': n0(v) for (a, k), v in Q.items() if a == S1}; V['t32x'] = n1(Q[S1, 'Triton, tile 32, 1 warps'] / Q[S1, 'CUDA, 256']); V['tx'] = n0(Q[S1, 'Triton, tile 1024, 4 warps'] / Q[S1, 'CUDA, 256'])
for a, h in re.findall(r'(\d+): ([\d.]+)', lo.split('\n')[1]): V[f'hit {a}'] = n0(100 * float(h))
q = re.findall(r'\| only its last call \| ([\d.]+)', read('out/launch.txt')); V['py last'] = n1(mid(q)); V |= {f'py {k}': n1(mid(re.findall(rf'per launch, us \| {n} \| ([\d.]+)', read('out/launch.txt')))) for k, n in (('Triton', 'as written'), ('PyTorch', 'PyTorch'))}; f = re.findall(r'all (\d+) \| the fingerprint .*?\) (\d+)$', read('out/launch.txt'), re.M); assert all(int(y) > .7 * int(x) for x, y in f) and len(f) == 3
qt = read('out/queue.txt'); PA = re.search(r'scores 0 to 31 ([\d.]+) \| 32 to 63 ([\d.]+)', qt).groups(); V |= {'pa': PA[0], 'pb': PA[1], 'pm': max(PA, key=float)}; assert PA[0] != PA[1]
for k, n in (('qu a', 'line by line'), ('qu b', 'compiled')): V[k] = n0(mid(re.findall(rf'card with a queue \| {n} \| ([\d.]+)', qt)))
assert abs(mid(re.findall(r'^one row, 0 to .*\| ([\d.]+)$', qt, re.M)) - 970) < 8
A8 = dict(re.findall(r'^65536 columns \| (.+?) \| ([\d.]+)$', read('out/advanced.txt'), re.M)); V |= {'ad 4': A8['Triton, 4 warps'], 'ad 8': A8['Triton, 8 warps'], 'ad t': A8['torch.softmax']}
CF = dict(re.findall(r'^mmwarps_w(\d+) \| ([\d.]+)$', read('out/configs.txt'), re.M)); V |= {f'wp {k}': f'{float(v):.2f}' for k, v in CF.items()}
F = re.findall(r'^three launches, ms: ([\d.]+)', read('out/first.txt'), re.M); V['cold'], V['warm'] = n0(mid(F[::2])), n0(mid(F[1::2]))

# ---- the output of the compiler
L = {l.split(' | ')[0]: {m[1]: int(m[2]) for m in (re.match(r'(.+) (\d+)$', x) for x in l.split(' | ')[1:])} for l in read('out/look.txt').split('\n') if ' | ' in l}
K = ['square, tile of 256', 'softmax, 1 row of 64', 'softmax, 8 rows of 64', 'matmul, float16']; assert all(L[k]['threads in a program'] == 128 for k in L) and L['matmul, float32 "ieee"']['tensor-core products'] == 0 and L['matmul, float32 "ieee"']['multiply and add'] == 992
V['look table'] = '\n'.join('<tr><td>' + n + '</td>' + ''.join(f'<td class="n">{("yes" if L[k][w] else "none") if w == "barriers" else format(L[k][w], ",")}</td>' for k in K) + '</tr>' for w, n in (('threads in a program', 'threads'), ('shuffles', 'shuffles (<code>shfl</code>)'), ('barriers', 'barriers (<code>bar.sync</code>)'), ('bytes of shared memory', 'bytes of shared memory'), ('tensor-core products', 'instructions for tensor cores')))
assert [L[k]['shuffles'] for k in K[1:3]] == [12, 8] and [L[k]['bytes of shared memory'] for k in K] == [0, 8, 0, 16384] and L[K[2]]['barriers'] == 0

# ---- Helion, the operation for torch.compile, the versions
W = {}
for n, t in re.findall(r'^softmax 2097152 \| (.+?) \| ([\d.]+)$', read('out/helion.txt'), re.M): W.setdefault('hl ' + n, []).append(t)
for n, t in re.findall(r'^x \* 0.5.*? \| (.+?) \| ([\d.]+)$', read('out/wrap.txt'), re.M): W.setdefault('wr ' + n, []).append(t)
W = {k: mid(v) for k, v in W.items()}; V |= {k: n0(v) for k, v in W.items()}
t = read('out/tools.txt').split('\n'); V['tools'] = 'driver ' + t[0].split(', ')[1] + ', PyTorch ' + t[1].split()[1].split('+')[0] + ', Triton ' + t[1].split()[3] + ', nvcc ' + re.search(r'V([\d.]+)', t[2])[1]
FILES = {n: read(n) for n in ('square.py', 'ten_numbers.py', 'softmax.py', 'matmul.py', 'turns.py', 'turns.cu')}
def cut(q):
    f, k = q.split(':'); m = re.search(r'(?:^#[^\n]*\n)?(?:^@[^\n]*\n)?^def ' + k + r'\([\s\S]*?(?=\n\n|\Z)', read(f), re.M); assert m, q; return m[0]
def func(q):
    f, k = q.split(':'); m = re.search(r'^__global__ void ' + k + r'\([\s\S]*?^\}', read(f), re.M); assert m, q; return m[0]
def part(q): f, k, w = q.split(':'); a, z = map(int, w.split('-')); return '\n'.join(cut(f'{f}:{k}').split('\n')[a - 1:z])
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        for t, fn in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('DEF', cut), ('PART', part), ('FUNC', func)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda k: e(fn(k[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s).replace('class=on>', 'class="on">'); sys.stdout.write(s.replace('@@READING@@', '33 min, plus 9 in closed asides.'))
else:
    g = lambda r: {q: round(T[f'softmax {r}', f'Triton, {q} row{"s" if q > 1 else ""}'], 2) for q in (1, 2, 4, 8, 16, 32, 64)}
    cf = {k: (float(t) if re.fullmatch(r'[\d.]+', t) else None) for k, t in re.findall(r'^(mm\S+) \| (.*)$', read('out/configs.txt'), re.M)}
    open(H + '/../parts/50_js_tt_data.js', 'w').write('// written by src/lesson18/fill.py from the recorded runs; do not edit by hand\nwindow.TTD=' + json.dumps(dict(path=PA, big=g(2097152), small=g(2048)), separators=(',', ':')) + ';\n')
    open(H + '/../parts/22a_js_measured.js', 'w').write('// written by src/lesson18/fill.py from lesson18/out/configs.txt; do not edit by hand. ms on the RTX 5090, null: OutOfResources\nwindow.TGM=' + json.dumps(dict(ms=cf, torch=float(re.search(r'^torch.matmul \| ([\d.]+)', read('out/configs.txt'), re.M)[1])), separators=(',', ':')) + ';\n')
