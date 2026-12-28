"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_rb_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program) and @@KERNEL file:name@@ (one function) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
def mid(v): v = sorted(float(x) for x in v); assert len(v) == 3, v; return v[1]
starts = lambda n: [s.strip('\n') for s in re.split(r'start \d\n', read(f'out/{n}.txt'))[1:]]
V = {}; td = lambda *c: '<tr>' + ''.join(f'<td class="n">{x}</td>' for x in c) + '</tr>\n'
# the five shapes
sh = [re.findall(r'(\d+) thread blocks of +(\d+): +(\d+) us, (\d+) wrong', s) for s in starts('shapes')]; assert all(len(s) == 5 and all(r[3] == '0' for r in s) for s in sh)
SH = {k: mid([s[i][2] for s in sh]) for i, k in enumerate('ABCDE')}; V |= {k: n0(v) for k, v in SH.items()}; V |= {'x worst': n0(SH['A'] / SH['D']), 'x E': n1(SH['E'] / SH['D'])}
# the wait. 2.95 cycles per ns: the clock during lesson 6's runs
W = starts('wait'); rd, ca = (mid([re.search(k + r': +(\d+) us', s.replace(', last', ' , last'))[1] for s in W]) for k in ('reads', 'turns of the sum')); assert all('last place right' in s for s in W)
wait = rd / 100; V |= {'rd us': n0(rd), 'ca us': n0(ca), 'rd ns': n0(wait), 'ca ns': n1(ca / 100), 'ca ns2': n2(ca / 100), 'rd cy': n0(round(wait * 2.95, -1)), 'rd ca': n0(rd / ca), 'alone': n0(2**28 * wait / 1e9), 'alone x': n0(round(2**28 * wait / 1e3 / SH['D'], -3))}
# groups of cases.cu
def rows(n):
    r = {}
    for s in starts(n):
        for l in s.split('\n'): f = l.split(' | '); r.setdefault((int(f[1]), int(f[2])), []).append(f[3:])
    return r
CU = {k: mid([x[1] for x in v]) for k, v in rows('curve').items()}; cv = lambda per, t: CU[(170 * per, t)]
V |= {f'c{t // 32}': n0(cv(1, t)) for t in (32, 64, 128, 256, 512, 1024)} | {'c12': n0(cv(12, 32)), 'm16': n0(cv(2, 256)), 'm24': n0(cv(3, 256)), 'm48': n0(cv(6, 256)), 'w32x32': n0(cv(32, 32)), 'w24x32': n0(cv(24, 32)), 'w8x32': n0(cv(8, 32)), 'tail by': n0(.75 * cv(24, 32) + .25 * cv(8, 32))}
V |= {'fly': n0(round(1700 * wait, -3)), 'fly sm': n0(round(1700 * wait / 170, -1)), 'need': n1(1700 * wait / 170 / 256)}
ST = {t: (b, mid([x[0] for x in v]), mid([x[1].split()[1] for x in v])) for (b, t), v in rows('start').items()}; rate = ST[32][0] / ST[32][2] / 1e3
V |= {'rate': n2(rate), 'e32': n0(ST[32][2]), 'e256': n0(ST[256][2]), 'e128': n0(ST[128][2]), 's768': n0(ST[768][1]), 'D2': n0(ST[256][1]), 'chk6': n0(round(1562500 / rate, -3)), 'chk6us': n0(1562500 / rate / 1e3)}
V['start rows'] = ''.join(td(t, n0(ST[t][0]), n0(ST[t][2]) + ' µs', n0(ST[t][1]) + ' µs') for t in (32, 64, 128, 256)); V['start all'] = ''.join(td(n0(t), n0(b), n0(e), n2(b / e / 1e3), n0(u)) for t, (b, u, e) in sorted(ST.items()))
OD = {t: mid([x[0] for x in v]) for (b, t), v in rows('odd').items()}; V |= {f'o{t}': n0(OD[t]) for t in (96, 100, 128)} | {'o100 by': n0(OD[128] * 1.28), 'o pc': n0(100 * (OD[100] / OD[128] - 1))}
WK = {k: mid([x[1] for x in v]) for k, v in rows('work').items()}; V['work rows'] = ''.join(td(n, n0(WK[k])) for n, k in ((1, (170, 32)), (2, (340, 32)), (4, (680, 32)), (8, (1360, 32)), (16, (340, 256)), (24, (4080, 32)), (32, (680, 256)), (48, (1020, 256))))
RM = {}
for s in starts('rooms'):
    for n, f, u in re.findall(r'rooms \| (.+?) \| (\d) thread blocks at once \| ([\d.]+)', s): RM.setdefault((n, int(f)), []).append(u)
V['room rows'] = ''.join(td(f, f'{100 * f * 8 / 48:.0f} %', n0(mid(RM[('tiles of 16', f)]))) for f in range(1, 7)); V['t32'] = n0(mid(RM[('tiles of 32', 1)]))
# registers
for p in '248': V['n' + p] = n0(mid(re.findall(rf'random, P {p} \| (\d+) us, 1000 results checked, 0 wrong', read('out/random.txt'))))
RG = {}
for p, cap, us, sp, rg in re.findall(r'P (\d) \| cap (\w+) \| (\d+) us, 1000 results checked, 0 wrong \| .*?(\d+) bytes spill stores.*?Used (\d+) registers', read('out/regs.txt') + '\n' + read('out/regs2.txt')): RG.setdefault((int(p), cap), [[], int(sp), int(rg)])[0].append(us)
assert len(RG) == 12, RG
def fits(regs, smem): return min(6, 16384 // (-(-regs // 8) * 256) * 4 // 8, 102400 // (smem + 1024))
R = {k: (mid(v[0]), v[1], v[2], fits(v[2], k[0] * 4096)) for k, v in RG.items()}; assert R[(8, 'none')][2:] == (96, 2) and R[(4, 'none')][2:] == (56, 4) and R[(2, 'none')][3] == 6 and R[(8, 'none')][1] == 0 == R[(4, 'none')][1]
row = lambda c: td(c, R[(8, c)][2], R[(8, c)][1], R[(8, c)][3], n0(R[(8, c)][0]) + ' µs')
V['reg rows'] = row('128') + row('none').replace('<tr>', '<tr class="on">') + ''.join(map(row, ('80', '64', '48'))); V['reg all'] = ''.join(map(row, ('none', '255', '160', '128', '112', '80', '72', '64', '48', '32'))).replace(' µs', '')
V |= {'p2': n0(R[(2, 'none')][0]), 'r2': str(R[(2, 'none')][2]), 't16': n0(mid(RM[('tiles of 16', 6)])), 'p8': n0(R[(8, 'none')][0]), 'p4': n0(R[(4, 'none')][0]), 'x spill': n0(R[(8, '64')][0] / R[(8, 'none')][0]), 'pc128': n0(100 * (1 - R[(8, '128')][0] / R[(8, 'none')][0])), 'r48': n0(R[(8, '48')][0]), 'sp48': str(R[(8, '48')][1])}
V['bounds rows'] = ''.join(f'<tr><td>{b}</td><td class="n">{r}</td><td class="n">{s}</td></tr>\n' for b, s, r in re.findall(r'^(.+?) \| .*?(\d+) bytes spill stores.*?Used (\d+)', read('out/bounds.txt'), re.M)); assert V['bounds rows'].count('<tr>') == 6 and 'minnctapersm will be ignored' in read('out/bounds.txt') and '(128), launched with 256 | cudaGetLastError(): invalid argument' in read('out/bounds.txt')
def num(s): m = re.match(r'([\d.,]+)', s); return float(m[1].replace(',', ''))
SP = [{l.split()[0]: num(l.split()[-1]) for l in b.strip().split('\n')} for b in re.split(r'== .*\n', read('out/spill.txt'))[1:]]
assert SP[0]['smsp__inst_executed_op_local_ld.sum'] == 0; V |= {'sp ld': n0(SP[1]['smsp__inst_executed_op_local_ld.sum'] / 1e6), 'sp st': n0(SP[1]['smsp__inst_executed_op_local_st.sum'] / 1e6), 'sp in': n0(SP[0]['smsp__inst_executed.sum'] / 1e6)}
CT = [{l.split()[0]: num(l.split()[-1]) for l in b.strip().split('\n') if l.strip().startswith(('sm', 'dram'))} for b in re.split(r'.*square_all\(.*\n', read('out/counts.txt'))[1:]]; assert len(CT) == 7
V |= {k: n0(CT[i]['sm__average_inst_latency_pipe_lsu_mem_lg_cmd_read.ratio'] / CT[i]['sm__cycles_elapsed.avg.per_second']) for k, i in (('n1', 0), ('n8w', 1), ('n16', 2), ('n48', 4))}
V |= {'aE': n0(CT[6]['sm__warps_active.avg.per_cycle_active']), 'aD': n0(CT[5]['sm__warps_active.avg.per_cycle_active']), 'a8': n0(SP[0]['sm__warps_active.avg.per_cycle_active'])}; A = read('out/ask.txt'); V['sq regs'] = re.search(r'square: registers (\d+)', A)[1]; F = read('out/fits.txt').split('\n'); m = re.fullmatch(r'cases (\d+), different 0', F[-1]); assert m; V['fits'] = m[1]; V['rules'] = n0(len(read('out/rules.txt').split('\n')))
# the runs of more.cu
one = lambda n, pat: mid(re.findall(pat, read(f'out/{n}.txt')))
V['load row'] = ''.join(f'<td class="n">{n0(one("load", rf"load . {w} warps on an SM . ([0-9]+)"))}</td>' for w in range(12, 17))
V |= {f's{w}': n0(one('load', rf'50 calculations more . {w} warps on an SM . (\d+)')) for w in (12, 16, 24)} | {'p12': n0(one('load', r'blocks of 384 . 12 warps on an SM . (\d+)')), 'one ns': n0(one('load', r'one thread . 16777216 squares . (\d+)') * 1e3 / 16777216)}
FR = {}
for l in re.findall(r'fair \| (.+)', read('out/fair.txt')): p, tile, rg, fit, th, us = l.split(' | '); FR.setdefault((int(p), tile, int(rg), int(fit), int(th)), []).append(us)
assert [k[4] for k in FR] == [1024, 1024, 1024, 512, 512]
V['fair rows'] = ''.join(f'<tr{" class=on" if p == 8 else ""}><td>{"1" if p == 1 else f"{p} × {p} = {p * p}"}</td><td class="n">{tile.replace("x", "×")}</td><td class="n">{rg}</td><td class="n">{fit} × {th // fit:,} = {th:,}</td><td class="n">{n0(mid(u))} µs</td></tr>\n' for (p, tile, rg, fit, th), u in FR.items()); V['f8'] = n0(mid(next(u for k, u in FR.items() if k[0] == 8)))
SR = {k: int(v.replace(',', '')) for k, v in re.findall(r'patch<(\d+, \d)> \| ([\d,]+)', read('out/reads.txt'))}; assert SR['16, 1'] == SR['32, 1']; V |= {'sh' + k[-1]: n0(v / 1e6) for k, v in SR.items()}
JP = {int(t): (int(f), one('jump', rf'jump . {t} . \d+ . fit {f} . ([\d.]+)'), one('jump', rf'jump . {t} . \d+ . fit {f} . [\d.]+ . nothing ([\d.]+)')) for t, f in re.findall(r'jump \| (\d+) \| \d+ \| fit (\d+)', read('out/jump.txt'))}
V['jump rows'] = ''.join(td(n0(t), JP[t][0], n1(JP[t][2]) + ' µs', n1(JP[t][1]) + ' µs') for t in (256, 512, 768, 800, 1024)); V |= {'j768': n1(JP[768][1]), 'j800': n1(JP[800][1]), 'rate1k': n2(ST[1024][0] / ST[1024][2] / 1e3)}; assert JP[512][1] < JP[256][1]
V |= {k: n0(one('ends', p)) for k, p in {'c first': r'170 x 1024 .*first (\d+), last', 'c last': r'170 x 1024 .*last (\d+)', 'd first': r'1048576 x 256 .*first (\d+), last', 'd last': r'1048576 x 256 .*last (\d+)', 'tail at': r'4081 at (\d+)'}.items()}
SQ = lambda m, t, f: one('short', rf'short . {m} squares . {t} . {f} . \d+ warps . ([\d.]+)')
V['short rows'] = ''.join(td(f'{f} × 8 = {f * 8}', n0(SQ(2**28, 256, f'held to fit {f}')) + ' µs') for f in (1, 2, 3, 6)); V |= {f'sh fit{f}': n0(SQ(2**28, 256, f'held to fit {f}')) for f in (2, 3, 6)} | {'j768 one': n1(SQ(10**7, 768, 'held to fit 1')), 'j768 two': n1(SQ(10**7, 768, 'free fit 2')), 'C-D': n0(SH['C'] - SH['D']), 'j512': n1(JP[512][1]), 'j512 e': n1(JP[512][2])}
OUT = {'shapes': '$ nvcc -arch=sm_120 launch_shapes.cu -o launch_shapes\n$ ./launch_shapes\n' + starts('shapes')[1], 'wait': '$ ./wait\n' + min(W, key=lambda s: abs(float(re.search(r'reads: +(\d+)', s)[1]) - rd)), 'ptxas': '$ nvcc -arch=sm_120 -Xptxas -v matmul_patch.cu -o matmul_patch\n' + read('out/ptxas.txt'), 'ptxas2': '$ nvcc -arch=sm_120 -Xptxas -v matmul_patch.cu -o matmul_patch\n' + '\n'.join(l for l in read('out/ptxas.txt').split('\n') if 'spill' in l or 'Used' in l), 'ask': '$ ./ask\n' + A}
FILES = {n: read(n) for n in ('launch_shapes.cu', 'wait.cu', 'matmul_patch.cu', 'ask.cu')}
def kernel(q): f, k = q.split(':'); m = re.search(r'(?:^//[^\n]*\n)*^__global__ void ' + k + r'\([\s\S]*?^\}', FILES[f], re.M); assert m, q; return m[0]
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        s = re.sub(r'@@OUT ([^@]+)@@', lambda k: e(OUT[k[1]]), s); s = re.sub(r'@@FILE ([^@]+)@@', lambda k: e(FILES[k[1]]), s); s = re.sub(r'@@KERNEL ([^@]+)@@', lambda k: e(kernel(k[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s).replace('@@READING@@', read('reading.txt')); sys.stdout.write(s)
else:
    nm = ('A: 170 × 32', 'B: 170 × 256', 'C: 170 × 1,024', 'D: 1,048,576 × 256', 'E: 8,388,608 × 32')
    data = dict(shapes=[[n, SH[k]] for n, k in zip(nm, 'ABCDE')], wait=dict(read=wait, calc=ca / 100), curve=[[1, cv(1, 32)], [2, cv(1, 64)], [4, cv(1, 128)], [8, cv(1, 256)], [12, cv(12, 32)], [16, cv(2, 256)], [24, cv(3, 256)], [32, cv(4, 256)], [48, cv(6, 256)]],
        caps=[[0 if c == 'none' else int(c), R[(8, c)][2], R[(8, c)][1], R[(8, c)][0]] for c in ('128', 'none', '80', '64')], start=[[t, ST[t][1], ST[t][2]] for t in (16, 32, 64, 128, 256, 512)], rate=round(rate, 2), rate1k=float(V['rate1k']),
        kernels=[['squares, one thread each', int(V['sq regs']), 0, 256, 2**28], ['matmul, 8 × 8 results', 96, 32768, 256, 1024 * 256], ['matmul, 4 × 4 results', 56, 16384, 256, 4096 * 256], ['matmul of lesson 8, tiles of 16', int(re.search(r'tiled_regs (\d+)', read('out/tiled.txt'))[1]), 2048, 256, 4096 * 4096]])
    open(H + '/../parts/50_js_rb_data.js', 'w').write('// written by src/lesson9/fill.py from the recorded runs; do not edit by hand\nwindow.RBD=' + json.dumps(data, separators=(',', ':'), ensure_ascii=False) + ';\n')
