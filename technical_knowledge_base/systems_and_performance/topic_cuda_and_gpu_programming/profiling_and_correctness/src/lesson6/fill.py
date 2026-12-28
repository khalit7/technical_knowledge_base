"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_mk_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program or a piece of it),
@@ROWS name@@ (cells or rows of a table) and @@TIME@@ filled in. Times on the page: the middle one of the three program starts."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); READING = '31 min, plus 12 in closed asides'
W = json.load(open(f'{H}/../../../src/world/numbers.json'))
n0 = lambda x: f'{round(x):,}'; n1 = lambda x: f'{x:,.1f}'
starts = lambda name: [s.strip().split('\n') for s in re.split(r'start \d\n', read(f'out/{name}.txt'))[1:]]
mid = lambda v: sorted(v)[len(v) // 2]
def col(name, key, field=1):                                                                  # "key | a | b": the middle of the three starts
    v = [float(re.sub(r'[^\d.]', '', l.split(' | ')[field])) for s in starts(name) for l in s if l.split(' | ')[0] == key]; assert len(v) == 3, (name, key, v); return mid(v)
MEM, L2, CALC, N = 1.70e12, 7.0e12, 121e12, 268435456
R = []                                                                                        # spread between starts, large launches only
def big(name, key, field=1):
    v = [float(re.sub(r'[^\d.]', '', l.split(' | ')[field])) for s in starts(name) for l in s if l.split(' | ')[0] == key]; R.append((max(v) - min(v)) / min(v)); return col(name, key, field)
# ---- the three ways
sw = {k: mid([float(re.search(re.escape(k) + r':\s+([\d.]+) us', '\n'.join(s))[1]) for s in starts('stopwatch')]) for k in ('stopwatch around the launch', 'stopwatch, launch and wait', 'two events on the card')}
t1, tw, te = sw.values(); tq, tqe = big('queued', 'four launches in the queue, stopwatch'), big('queued', 'four launches in the queue, stopwatch', 3)
# ---- first launches, rest, scatter
fi = {k: col('first', f'launch {k}', 2) for k in (1, 2, 3, 4, 5, 300)}; fe = col('first_eager', 'launch 1', 2)
RS = lambda k, j: mid([float(re.search(r'[\d.]+$', l.split(' | ')[j])[0]) for st in starts('rest') for l in st if l.split(' | ')[0] == k]); C20 = mid([int(re.search(r'\((\d+) MHz', l)[1]) for st in starts('pause') for l in st if l.startswith('after 20 s')]); wclk = mid([int(re.search(r'\| (\d+) MHz', st[0])[1]) for st in starts('pause')])   # clocks: a run of their own, with nvidia-smi
R20 = [float(l.split('whole ')[1].split()[0]) for st in starts('rest') for l in st if l.startswith('20 s')]
sp = {}
for st in starts('spread'):
    for l in st: p = re.findall(r'(?:least|middle|mean|most) ([\d.]+)', l); sp.setdefault(int(re.search(r'n (\d+)', l)[1]), []).append([float(x) for x in p] + [[float(x) for x in l.split('|')[-1].split()]])
sp = {n: sorted(v, key=lambda r: (r[1], r[3]))[1] for n, v in sp.items()}                     # the start with the middle median
# ---- the ladder of calculations
LS = [0, 8, 64, 128, 256, 320, 512, 1024]; lad = {s: big('ladder', f'steps {s}' if s else 'square') for s in LS}; calcs = lambda s: 2 * s if s else 1
lb = N * 8 / MEM * 1e6; lc = lambda s: N * calcs(s) / CALC * 1e6
flat = max(calcs(s) for s in LS if lad[s] < 1.01 * lad[0])
s32, s256 = big('shapes', 'square, thread blocks of 32'), big('shapes', 'square, thread blocks of 256')
# ---- sizes
SZ = {}
for st in starts('sizes'):
    for l in st: p = l.split(' | '); SZ.setdefault(int(p[0][2:]), []).append((float(p[1].split()[1]), float(p[2].split()[1])))
SZ = {n: (mid([a for a, _ in v]), mid([b for _, b in v])) for n, v in SZ.items()}
lim = lambda n: 8 * n / (L2 if 8 * n < 88e6 else MEM) * 1e6
bg = {b: mid([float(re.search(r'square ([\d.]+)', l)[1]) for st in starts('bigger') for l in st if f'blocks of {b} ' in l]) for b in (256, 512, 768, 800, 1024)}
bn = {b: mid([float(re.search(r'nothing ([\d.]+)', l)[1]) for st in starts('bigger') for l in st if f'blocks of {b} ' in l]) for b in (256, 512, 768, 800, 1024)}
clk = mid([int(re.search(r'only calculating \| (\d+) MHz', '\n'.join(s))[1]) for s in starts('clock')]); assert all('100 %' in s[0] for s in starts('util'))
PT = lambda k: col('torch', k)
def torchrow(name): v = [[float(x) for x in re.findall(r'(?:first|second|third|last 100) (\d+)', l)] for s in starts('torch') for l in s if l.startswith(name + ' |')]; assert len(v) == 3; return [mid(x) for x in zip(*v)]
c1, _, _, c3 = torchrow('torch.compile')
diff = max(float(l.split()[-1]) for l in read('out/check.txt').split('\n') if l.startswith('check')); assert diff < 1e-5
usm = lambda v: n0(v) if v >= 100 else n1(v)
V = {'t1': n1(t1), 'tq': n0(tq), 'te': n0(te), 'tw': n0(tw), 'tqe': n0(tqe), 'five': n0(5 * te), 'absurd': n0(round(8 * N / t1 / 1e6, -1)), 'p1': n1(PT('stopwatch around x * x')), 'pw': n0(PT('stopwatch and synchronize')), 'pe': n0(PT('two events')),
     'fx': n0(fi[1] / fi[300]), 'f1': n0(fi[1]), 'f300': n1(fi[300]), 'fe': n1(fe), 'c1': n0(c1 / 1000), 'c3': n0(c3), 'cm': n0(c1 / 10000),
     'tread': '632', 'sqbw': f'{8 * N / te / 1e6:.2f}', 'clk': n0(clk), 'pk': n0(43520 * clk / 1e6), 'flat': str(flat), 's256': n0(s256), 's32': n0(s32), 'sh32': n0(100 * lb / s32), 'bw2048': f'{8 * N / lad[1024] / 1e6:.2f}', 'bwsh': n0(100 * 8 * N / lad[1024] / 1e6 / 1.7), 'sh2048': n0(100 * lc(1024) / lad[1024]),
     'z10': n1(SZ[10000000][0]), 'over': n0(100 * 47.06 / SZ[10000000][0]), 'sz10': n0(100 * lim(10000000) / SZ[10000000][0]), 'z1': n1(SZ[1000000][0]), 'z100k': n1(SZ[100000][0]), 'n100k': n1(SZ[100000][1]), 'n1m': n1(SZ[1000000][1]), 'n10': n1(SZ[10000000][1]), 'n268': n0(SZ[N][1]), 'n1': n1(SZ[1000][1]), 'b1024': n1(bg[1024]), 'b512': n1(bg[512]), 'r20a': n0(min(R20)), 'r20b': n0(max(R20)), 'b256': n1(bg[256]), 'spread': f'{100 * max(R):.1f}', 'diff': f'{diff:.7f}', 'date': '27 December 2026', 'days': '27 and 28 December 2026'}
DT = [re.match(r'1,024 steps, (.*?) \| ([\d.]+) \| (\d+) MHz, ([\d.]+) W', l).groups() for s in starts('data') for l in s]; dt = lambda k, j: mid([float(r[j]) for r in DT if r[0] == k]); assert len(DT) == 12 and min(float(r[3]) for r in DT) > 595
V.update(varied=n0(dt('0 to 499.5', 1)), order=n0(col('order', 'steps 1024')), l1024=n0(lad[1024]), zeros=n0(dt('all numbers 0', 1)), clkz=n0(dt('all numbers 0', 2)), clkw=n0(dt('0 to 499.5', 2)))
assert abs(col('ladder', 'steps 1024') / 4979 - 1) < .1                            # the same kernel as the course world's
tr = lambda cells, on=0: f'<tr{" class=on" if on else ""}>' + ''.join(cells) + '</tr>'; n = lambda v: f'<td class="n">{v}</td>'; t = lambda v: f'<td>{v}</td>'
FN = {k: (col('fine', f'n {k}', 1), col('fine', f'n {k}', 2)) for k in (1, 100000, 1000000, 3000000, 5000000)}; assert all(.2 < a - b < .5 for a, b in FN.values())
V.update(f100=n1(FN[100000][0]), e100=n1(FN[100000][1]), d100=f'{round(FN[100000][0], 1) - round(FN[100000][1], 1):.1f}', lim5=n1(lim(5000000)), n256b=n1(bn[256]), n1024=n1(bn[1024]), sum1024=n1(round(bn[1024], 1) + 11.4))
E32 = big('empty', 'nothing, 8388608 thread blocks of 32'); SPD = lambda k, j=1: mid([float(re.search(r'[\d.]+', l.split(' | ')[j])[0]) for st in starts('speeds') for l in st if l.split(' | ')[0] == k]); RG = {k: mid([float(re.search(k + r'\s+([\d.]+) us', '\n'.join(st))[1]) for st in starts('registers')]) for k in ('w_orig', 'w_chainR4', 'o_orig', 'o_chainR5', 'o_two', 'o_two5')}; TK = [float(x.replace(',', '')) / 1e6 for x in re.findall(r'work.*?cycle ([\d,.]+)', read('out/count.txt'), re.S)]
V.update(rw20=n0(RS('20 seconds', 3)), rk20=n1(RS('20 seconds', 4)), rsmi=n0(RS('no rest, nvidia-smi asked', 3)), rw1=n0(RS('1 second', 3)), rk1=n0(RS('1 second', 4)), wclk=n0(wclk), rclk=n0(C20), wspeed=f"{4 * N / SPD('write only') / 1e6:.2f}", chg=n0(SPD('multiply and add, values keep changing')), mulonly=n0(SPD('only multiply')), e32=n0(E32), sum268=n0(float(n0(SZ[N][1])) + 1263), pkw=n1(121 * dt('0 to 499.5', 2) / 2895), did=n1(N * 2048 / dt('0 to 499.5', 1) / 1e6), didsh=n0(100 * (N * 2048 / dt('0 to 499.5', 1) / 1e6) / (121 * dt('0 to 499.5', 2) / 2895)), regslow=f"{min(v for v in RG.values() if v > 7000):,.0f} to {max(RG.values()):,.0f}", regfast=f"{RG['o_two5']:,.0f} to {RG['w_orig']:,.0f}", tk1=n1(TK[0]), tk2=n1(TK[1]))
shown = lambda v: f'{v:.2f}' if v < 10 else f'{v:.1f}' if v < 100 else f'{v:.0f}'
ROWS = {'first': ''.join(n(n0(fi[k]) if fi[k] >= 20 else n1(fi[k])) for k in fi), 'rest': '\n'.join(tr([t(a), n(usm(RS(k, 2))), n(usm(RS(k, 3))), n(n1(RS(k, 4)))], a[:2] == '20') for a, k in (('none', 'no rest'), ('1 second', '1 second'), ('5 seconds', '5 seconds'), ('20 seconds', '20 seconds'))),
    'spread': '\n'.join(tr([t(f'{k:,}'), n(usm(v[0])), n(usm(v[1])), n(usm(v[3]))]) for k, v in sp.items()),
    'ladder': '\n'.join(tr([n(n0(s)), n(n0(calcs(s))), n(n0(lb)), n(n0(lc(s)) if lc(s) >= 100 else n1(lc(s))), t('calculations' if lc(s) > lb else 'bytes'), n(n0(lad[s]))], s in (0, 1024)) for s in LS),
    'fit': '\n'.join(tr([n(f'{b:,}'), n(str(1536 // b)), n(n1(e)), n(n1(q))]) for b, e, q in [(256, SZ[10000000][1], SZ[10000000][0])] + [(b, bn[b], bg[b]) for b in (512, 768, 800, 1024)]),
    'fine': '\n'.join(tr([n(f'{k:,}'), n(f'{b:.1f}'), n(f'{a:.1f}'), n(f'{round(a, 1) - round(b, 1):.1f}')]) for k, (a, b) in FN.items()),
    'sizes': '\n'.join(tr([n(f'{k:,}'), n(f'{(k + 255) // 256:,}'), n(usm(SZ[k][1])), n(f'{float(shown(lim(k))):,}'), n(usm(SZ[k][0])), n(n0(100 * float(shown(lim(k))) / float(usm(SZ[k][0]).replace(',', ''))) + ' %')]) for k in (100000, 1000000, 10000000, 100000000, N))}
src, cs = read('stopwatch.cu'), read('cases.cu')
ev = src[src.index('  cudaEvent_t a, b;'):]; piece = lambda a: next(l.strip() for l in ev.split('\n') if a in l)
strip = lambda l: re.sub(r'^CHECK\((.*)\);', r'\1;', re.sub(r'\s+//', '   //', l))
FILES = {'stopwatch.cu': src, 'middle': re.search(r'double middle[\s\S]*?\n\}', src)[0],
    'events': '\n'.join(strip(piece(a)) for a in ('cudaEvent_t a, b', 'cudaEventCreate(&a)', 'cudaEventCreate(&b)')) + '\n\n' + '\n'.join(strip(piece(a)) for a in ('cudaEventRecord(a)', 'square<<<', 'cudaEventRecord(b)', 'cudaEventSynchronize(b)', 'float ms;', 'cudaEventElapsedTime')),
    'work': '__global__ void work(const float* x, float* y,\n                     int steps, float a, float b) {\n  int i = blockIdx.x * blockDim.x + threadIdx.x;\n  float v = x[i];\n#pragma unroll 64\n  for (int k = 0; k < steps; k++) v = v * a + b;\n  y[i] = v;\n}'}
for l in ('float v = x[i];', '#pragma unroll 64', 'for (int k = 0; k < steps; k++) v = v * a + b;', 'y[i] = v; }'): assert l in cs[cs.index('__global__ void work('):cs.index('__global__ void work_order')], l
OUT = {'stopwatch': '\n'.join(next(s for s in starts('stopwatch') if f'{te:.0f}' in s[3]))}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('ROWS', ROWS, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], s)
        sys.stdout.write(s)
else:
    S = W['stages']; M = lambda name: next(st['times, µs'][name]['median'] for st in S.values() if name in st.get('times, µs', {}))
    data = dict(t=[t1, tq, te], scatter=sp[1000000][4], scatmid=sp[1000000][1], ladder=[[calcs(s), lad[s]] for s in LS], shapes=[s256, s32], empty32=E32, sizes=[[k, float(usm(a).replace(',', '')), float(usm(b).replace(',', ''))] for k, (a, b) in SZ.items()], sqbw=8 * N / te / 1e6, matmul=[M('4096 x 4096 x 4096, plain'), M('4096 x 4096 x 4096, cuBLAS')])
    open(H + '/../parts/50_js_mk_data.js', 'w').write('// written by src/lesson6/fill.py from the recorded runs; do not edit by hand\nwindow.MKD=' + json.dumps(data, separators=(',', ':')) + ';\n'); print(V); print(ROWS)
