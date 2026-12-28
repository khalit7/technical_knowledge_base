"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_yk_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder) and @@FN file:name@@ (one function or kernel, with its comment and template line) filled in. It stops if a run no longer supports a statement."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); out = lambda n: read(f'out/{n}.txt')
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; q = lambda x: n0(x) if x >= 100 else n1(x)
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
starts = lambda n: [s.strip('\n') for s in re.split(r'^start \d\n', out(n), flags=re.M)[1:]]
V, OUT = {}, {}
OUT['first'] = '\n'.join(out('first').split('\n')[:6]); assert 'square is back\nTraceback' in OUT['first'] and 'right = x * x' in OUT['first'] and OUT['first'].endswith('invalid resource handle')
L = out('library'); a, b = L.split('== ext\n'); assert a.count('@libcudart.so.11.0') == 2 and b.count('@libcudart.so.13') == 4

# ---- the streams
S, M = starts('sometimes'), starts('sometimes_mine'); R = lambda s: [int(x) for x in re.findall(r'wrong in (\d+) of 200', s)]
assert len(S) == len(M) == 3 and all(R(s)[0] == 0 < R(s)[1] < 60 for s in S) and all(R(s) == [0, 0] for s in M)
ag = [int(x) for x in re.findall(r'wrong in (\d+) of 200', out('again'))]; some = [x for x in ag if x]; assert ag.count(0) == 1; V |= {'ag n': str(len(ag)), 'ag lo': str(min(some)), 'ag hi': str(max(some))}
one = S[0]; OUT['sometimes'], OUT['sometimes mine'] = one, M[0]; ro = [int(x) for x in re.search(r'^  rounds ([\d ]+)$', one, re.M)[1].split()]; assert len(ro) == R(one)[1]
k, n, got, want = [int(x) for x in re.search(r'round (\d+): (\d+) of 1000 numbers are (\d+), not (\d+)', one).groups()]; assert got == (k - 1) ** 2 and want == k * k
assert n == 232; V |= {'rk': str(k), 'rk1': str(k - 1), 'rg': f'{got:,}'}
V |= {'n side': str(len(ro)), 'n all': str(sum(R(s)[1] for s in S)), 'n mine': 'none'}
OUT_c = lambda t: t[t.index('parts of'):]
c = re.findall(r'^(.+) after the search: crashed in (\d) of 8 starts$', out('crash'), re.M); assert [x[0] for x in c] == ['no wait', 'wait', 'mine, no wait', 'pool switched off, no wait'] and [x[1] for x in c[1:]] == ['0'] * 3 and int(c[0][1]) > 2; V['cr a'] = c[0][1]
V['reuse'] = re.search(r'freed: (\d+) of 20', out('reuse'))[1]
ev = {int(a): (int(b), float(d), float(c)) for a, b, d, c in re.findall(r'^(\d) more fills: (\d+) of 1000 rounds wrong, fitted period ([\d.]+) \(agreement ([\d.]+)\)', out('every'), re.M)}; assert list(ev) == [0, 1, 2, 4] and all(c > .9 and abs(d * (e + 1) - 17.07) < .1 for e, (_, d, c) in ev.items()); V |= {f'ev{e}': n1(ev[e][1]) for e in ev} | {'evn': str(ev[0][0]), 'evm': str(int(1000 / ev[0][1]))}; assert all(min(k % 17.07, 17.07 - k % 17.07) < 1.2 for k in ro)
F = out('forgot'); assert F.startswith('scores.grad None\nweight.grad tensor') and 'warning: mine::softmax: an autograd kernel was not registered' in F

# ---- small programs
for n in ('square_back', 'pieces', 'by_type', 'nudge32', 'one_row', 'way_back', 'train', 'write', 'compiled', 'shop', 'package', 'safe'): OUT[n] = out(n)
OUT['nudge32'] = '\n'.join(l for l in OUT['nudge32'].split('\n') if l.startswith('torch.float'))
assert 'loss   0.75\nslopes [0.1875, -0.7, 0.45, 0.0625]' in OUT['one_row'] and 'float64 gradcheck says True' in OUT['nudge32'] and 'float32 gradcheck says False' in OUT['nudge32']
T = re.findall(r'^ +(\d+) +([\d.]+) +([\d.]+)$', OUT['train'], re.M); assert len(T) == 6 and all(x == y for _, x, y in T)
w = [re.search(r"'.*'", l)[0] for l in OUT['write'].split('\n')]; assert w[0] == w[1]
wb = dict(re.findall(r'^(.+?) +([\d.e+-]+)$', OUT['way_back'], re.M)); f = {k: float(v) for k, v in wb.items()}; least = min(v for k, v in f.items() if k != 'ours'); assert f['ours'] < 1e-7 and least > 2e6 * f['ours'] and least > 1e-3
sci = lambda x: (lambda m, e: f'{m} × 10<sup>−{int(e[1:])}</sup>')(*f'{x:.0e}'.split('e')); V |= {'wb ours': sci(f['ours']), 'wb least': f'{least:.3f}'.rstrip('0')}
OUT['compiled'] = OUT_c(OUT['compiled'])
assert 'parts of the model: 1  calls of our softmax: 4' in OUT['compiled']; c1, c2 = re.search(r'loss ([\d.]+) compiled ([\d.]+)', OUT['compiled']).groups(); assert c1 == c2 and float(re.search(r'at most (\S+)', OUT['compiled'])[1]) < 1e-6
assert OUT['shop'].split('\n')[0] == 'True' and 'part of a table right: False' in OUT['shop'] and 'slope 1.0 right: 0.5' in OUT['shop'] and int(re.search(r'wrong rounds: (\d+)', OUT['shop'])[1]) > 50
o = out('opcheck'); assert o.count('SUCCESS') == 8 and o.count(' True') == 4 and '0 errors' in OUT['safe'] and 'sizes with an error: 0' in OUT['safe']
V['n mm'] = re.search(r'wrong rounds (\d+) of 200', o)[1]; assert int(V['n mm']) > 190
names = [re.sub(r'^#\d+ (?:0x\w+ in )?', '', l) for l in out('stack').split('\n') if re.match(r'#\d', l)]
pick = [('__cudaLaunchKernel', '__cudaLaunchKernel'), ('gpu_kernel_impl<', 'gpu_kernel_impl&lt;BinaryFunctor&lt;float, float, float, MulFunctor&gt;&gt;'), ('mul_kernel_cuda', 'at::native::mul_kernel_cuda'), ('wrapper_CUDA_mul_Tensor', 'wrapper_CUDA_mul_Tensor'), ('mul_Tensor::redispatch', 'at::_ops::mul_Tensor::redispatch'), ('VariableType::(anonymous namespace)::mul_Tensor', 'torch::autograd::VariableType::mul_Tensor'), ('mul_Tensor::call', 'at::_ops::mul_Tensor::call'), ('THPVariable_mul(', 'THPVariable_mul')]
at = [next(i for i, l in enumerate(names) if p in l and 'wrap_kernel' not in l) for p, _ in pick]; assert at == sorted(at) and len(names) - len(pick) == 3, (at, len(names)); V['stack'] = '\n'.join(t for _, t in pick)

# ---- times
A = {}
for r, n, fw, bk in re.findall(r'^alone \| (\d+) rows \| (\w+) \| forward ([\d.]+) us \| back ([\d.]+) us', out('alone'), re.M): A.setdefault((n, r), []).append((fw, bk))
for n, a_, b_ in re.findall(r'^count \| 2048 rows \| (\w+) \| forward (\d+) orders, \d+ kernels \| back (\d+) orders', out('alone'), re.M): V[f'lf {n}'], V[f'lb {n}'] = a_, b_
al = {k: [mid(x) for x in zip(*v)] for k, v in A.items()}; assert [V[x] for x in ('lf PyTorch', 'lb PyTorch', 'lf ours', 'lb ours')] == ['4', '5', '1', '1']
for (n, r), (x, y) in al.items(): V[f'fw {n} {r}'], V[f'bk {n} {r}'] = q(x), q(y)
V['dir small'] = q(mid(re.findall(r'^direct \| 2048 rows .*? as in mine.cu ([\d.]+) us', out('alone'), re.M)))
sb = sorted(float(x[1]) for x in A['ours', '2048']); V |= {'sb lo': n0(sb[0]), 'sb hi': n0(sb[-1])}
big = '2097152'; LIM = 3 * 134217728 * 4 / 1.7e6; assert round(LIM) == 947 or round(LIM) == 948, LIM
V |= {'sh back': n0(100 * LIM / al['ours', big][1]), 'x back': n1(al['PyTorch', big][1] / al['ours', big][1])}
vis = re.findall(rf'^direct \| {big} rows \| back, hidden places unread ([\d.]+) us \| as in mine.cu ([\d.]+) us \| largest difference 0', out('alone'), re.M); V['vis'], V['vis all'] = n0(mid(x[0] for x in vis)), n0(mid(x[1] for x in vis))
ST = {}
for f_, a_ in (('step', 't'), ('stepc', 'c')):
    for n, t, l, k_ in re.findall(r'^step \| \w+ \| (.+?) \| (\d+) us \| .*? \| (\d+) orders \| (\d+) kernels', out(f_), re.M): ST.setdefault((a_, n), []).append((t, l, k_))
st = {k: mid(x[0] for x in v) for k, v in ST.items()}; la = {k: {x[1:] for x in v} for k, v in ST.items()}; assert all(len(v) == 1 for v in la.values())
for (a_, n), t in st.items(): V[('st ' if a_ == 't' else 'sc ') + n] = n0(t); V[('sl ' if a_ == 't' else 'cl ') + n], V[('sk ' if a_ == 't' else 'ck ') + n] = next(iter(la[a_, n]))
assert int(V['sl PyTorch']) - 28 == int(V['sl ours']) and V['cl PyTorch'] == V['cl ours'] and st['t', 'one call'] < st['t', 'ours'] < st['t', 'PyTorch'] and st['t', 'ours, rule in C++'] < st['t', 'ours']
rest_ = lambda k: int(V[k[0] + 'l ours']) - int(V[k[0] + 'k ours']); V |= {'cfill': str(rest_('s') - rest_('c')), 'ckern': str(int(V['ck ours']) - int(V['sk ours']))}; assert int(V['sk PyTorch']) - int(V['sk ours']) == 20
V |= {'gain': n0(st['t', 'PyTorch'] - st['t', 'ours']), 'gain pc': n0(100 * (1 - st['t', 'ours'] / st['t', 'PyTorch']))}
away = lambda a_, x, y: sorted(int(b[0]) - int(a[0]) for a, b in zip(ST[a_, x], ST[a_, y])); ga, df = away('t', 'ours', 'PyTorch'), away('c', 'PyTorch', 'ours'); assert ga[0] > 0 < df[0]
cc = away('c', 'ours, rule in C++', 'ours'); assert cc[0] > 0; V |= {'cc lo': str(cc[0]), 'cc hi': str(cc[-1])}
V |= {'gain lo': str(ga[0]), 'gain hi': str(ga[-1]), 'df lo': str(df[0]), 'df hi': str(df[-1])}
pr = [int(f) + int(b) for f, b in re.findall(r'^step \| compiled \| (?:PyTorch|ours) \| \d+ us \| processor (\d+) forward (\d+) back', out('stepc'), re.M)]; dp = sorted(b - a for a, b in zip(pr[::2], pr[1::2])); assert len(dp) == 3 and dp[0] > 0; V |= {'dp lo': str(dp[0]), 'dp hi': str(dp[-1])}
I = out('inside'); us = lambda n: mid(re.findall(rf'^processor \| {n}\S* \| 4 in a step \| ([\d.]+) us', I, re.M)); tf, tb, fw, bk = us('triton_per_fused__softmax_masked_fill'), us('triton_per_fused__softmax_backward'), us(r'mine\.softmax(?!_)'), us(r'mine\.softmax_back')
assert abs(tf - tb) < .35 and I.count('| PyTorch 4 | ours 0 |') == 6 == I.count('| PyTorch 0 | ours 4 |'), (tf, tb); tri = round((tf + tb) / 2, 1); su = 4 * (fw + bk - 2 * tri); assert su < df[0] + 5, (su, df)
V |= {'pc tri': n1(tri), 'pc fw': n1(fw), 'pc bk': n1(bk), 'pc sum': n0(su)}
wd = {n: mid(re.findall(rf'^attention \| {n} \| ([\d.]+) us', out('wide'), re.M)) for n in ('PyTorch', 'our softmax', 'our attention', 'one call')}; V |= {f'at {n}': n0(v) for n, v in wd.items()}; assert wd['one call'] < wd['our attention'] < wd['our softmax'] < wd['PyTorch']

FILES = {n: read(n) for n in os.listdir(H) if n.endswith(('.py', '.cu')) and n not in ('fill.py',)}
def fn(a):
    f_, k = a.split(':'); s = FILES[f_]
    m = re.search(rf'^def {k}\([\s\S]*?(?=\n\n\n)', s, re.M) if f_.endswith('.py') else re.search(rf'(?:^//[^\n]*\n)*(?:^template[^\n]*\n)?^[\w:<> ]*\b{k}\((?:[^;{{]*)\{{[\s\S]*?^\}}', s, re.M)
    assert m, a; return re.sub(r'^// -+[^\n]*\n\s*', '', m[0])
if len(sys.argv) > 1:
    for f_ in sys.argv[1:]:
        s = open(f_).read(); e = lambda x: html.escape(x, quote=False)
        for t, g in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('FN', fn)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda m: e(g(m[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], s); sys.stdout.write(s.replace('@@READING@@', '33 min, plus 17 in closed asides.'))
else:
    data = dict(rounds=ro, back=f, large=dict(pf=al['PyTorch', big][0], pb=al['PyTorch', big][1], of=al['ours', big][0], ob=al['ours', big][1]))
    open(H + '/../parts/50_js_yk_data.js', 'w').write('// written by src/lesson20/fill.py from the recorded runs; do not edit by hand\nwindow.YKD=' + json.dumps(data, separators=(',', ':')) + ';\n')
