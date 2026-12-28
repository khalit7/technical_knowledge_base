"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_rm_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program or a piece of it),
@@ROWS name@@ (rows of a table) and @@TIME@@ filled in. Times on the page: the middle of the three program starts (the puzzle: the start whose rows are the middle ones)."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); READING = '33 min, plus 8 in closed asides'
n0 = lambda x: f'{int(x + .5):,}'; f1 = lambda x: f'{x:.1f}'
def starts(name):
    r = {}
    for l in read(f'out/{name}.txt').split('\n'):
        p = l.split(' | ')
        if len(p) == 4: assert p[2] == '0', l; r.setdefault(p[1], []).append(float(p[3]))
        elif len(p) == 2: r.setdefault(p[0], []).append(float(p[1]))
    assert all(len(v) == 3 for v in r.values()), name; return r
T = {k: starts(k) for k in ('every', 'size', 'shapes', 'layout', 'lookup', 'stretched', 'blocks', 'torch', 'near', 'lines', 'more_rows', 'more_small', 'more_bias', 'more_speed', 'more_points', 'more_tables', 'more_quarters', 'more_far', 'more_sorted', 'more_clock')}; mid = lambda g, k: sorted(T[g][k])[1]
def counts(g):
    r = {}
    for l in read(f'out/{g}.count.txt').split('\n'): p = l.split(' | '); r[p[0]] = {a.replace('l1tex__', '').replace('_pipe_lsu_mem_global_op_ld', '').replace('_bytes_mem_lg_op', ''): float(b) for a, b in (x.rsplit(' ', 1) for x in p[2:])}; r[p[0]]['shape'] = p[1]
    return r
C = {k: counts(k) for k in ('every', 'size', 'shapes', 'layout', 'lookup', 'stretched', 'blocks', 'pattern', 'near', 'lines', 'more_rows', 'more_bias', 'more_points', 'more_tables')}; RD = 'dram__bytes_op_read'; L2 = 'm_xbar2l1tex_read_ld'; ST = 'm_l1tex2xbar_write_st'
# ---- the puzzle: the start in the middle
raw = [s.rstrip().split('\n') for s in re.split(r'start \d\n', read('out/puzzle.txt'))[1:]]; pz = [[int(re.search(r'(\d+) us, wrong: 0$', l)[1]) for l in s] for s in raw]; k = sorted(range(3), key=lambda j: pz[j][1])[1]; tc, tr, tt = pz[k]
host = sorted([float(x) for x in l] for l in zip(*[re.findall(r'([\d.]+) ms', s) for s in re.split(r'start \d\n', read('out/host.txt'))[1:]])); hr, hc = sorted(host[0])[1], sorted(host[1])[1]; assert hr < hc
src, cs = read('puzzle.cu'), read('cases.cu')
def kernel(name, s=src): return re.search(r'__global__ void ' + name + r'\([\s\S]*?\n\}', s)[0]
two = '// one thread adds one column\n' + kernel('sum_columns') + '\n\n// one thread adds one row\n' + kernel('sum_rows')
FILES = {'puzzle.cu': src, 'two': two, 'together': '// one thread block of 256 threads adds one row together\n' + kernel('sum_rows_together'), 'every': kernel('every', cs), 'add': kernel('add', cs), 'strided': re.search(r'y\[i\] = x\[i\] \+ b\[.*?;', kernel('add', cs))[0], 'command': read('command.sh'), 'lookup': kernel('look_up', cs), 'contiguous': read('contiguous.py'),
    'layout': 'out[i] = p[3 * i] + p[3 * i + 1] + p[3 * i + 2];   // packed\nout[i] = x[i] + y[i] + z[i];                       // three arrays\n\nout[i] = p[3 * i];                                 // packed, only x\nout[i] = x[i];                                     // three arrays, only x'}
for a in ('out[i] = p[3 * i] + p[3 * i + 1] + p[3 * i + 2];', 'out[i] = x[i] + y[i] + z[i];', 'out[i] = p[3 * i];', 'out[i] = x[i];'): assert a in cs
OUT = {'command': '\n'.join(re.sub(r'^ +', '', l) for l in read('out/command.txt').split('\n')), 'puzzle two': '$ nvcc -arch=sm_120 puzzle.cu -o puzzle\n$ ./puzzle\n' + '\n'.join(raw[k][:2]), 'puzzle three': raw[k][2], 'contiguous': '$ python contiguous.py\n' + read('out/contiguous.txt')}
S = C['shapes']; Q = 'sectors'; sc, sr = S['16384 x 16000, columns'], S['16384 x 16000, rows']; reads = sc['t_requests']; assert sc['t_sectors'] == 4 * reads and sr['t_sectors'] == 32 * reads and sr['t_set_accesses'] == 32 * reads and sc['t_set_accesses'] == reads and sc[RD] == sr[RD]
shapes = {s: [mid('shapes', f'{s}, {w}') for w in ('columns', 'rows')] for s in ('16384 x 16000', '65536 x 4000', '4000 x 65536', '1024 x 256')}
copy = re.search(r'float32 \| MATH .*copies: yes, ([\d.]+) us', read('out/attention_ways.txt'))[1]
big = '67108864 numbers, step '; ev = [1, 2, 4, 8, 16]; W = 268.435456e6; least = lambda r: (r + W) / 1.7e6; MB = lambda b: n0(b / 1e6); GB = lambda b: f'{b / 1e9:.2f}'
sizes = [1 << k for k in range(20, 27)]; sz = [[s] + [mid('size', f'{s} numbers, step {j}') for j in (1, 8)] + [C['size'][f'{s} numbers, step {j}'][RD] for j in (1, 8)] for s in sizes]; fac = {s[0]: s[2] / s[1] for s in sz}
WI = [1, 2, 4, 8, 16, 32, 64, 256, 4096]; lk = [[w] + [mid('lookup', f'{o}, rows of {w}') for o in ('in order', 'by chance')] + [C['lookup'][f'{o}, rows of {w}'][RD] for o in ('in order', 'by chance')] for w in WI]; lw = {x[0]: x for x in lk}
BL = [('1 rows x 256 columns', '1 × 256', 256, 4), ('32 rows x 8 columns', '32 × 8', 8, 1), ('64 rows x 4 columns', '64 × 4', 4, 1), ('256 rows x 1 columns', '256 × 1', 1, 1)]
def pieces(k, bias): c = C['blocks'][k]; v = (c['t_sectors'] - bias * c['t_requests'] / 2) / (c['t_requests'] / 2); assert abs(v - round(v)) < 1e-6; return round(v)
pat = []
for k, c in C['pattern'].items():
    _, cols, wide, st = k.split(); cols, wide, st = int(cols), int(wide), int(st); hand = len({(t // wide * cols + t % wide * st) // 8 for t in range(32)}); line = len({(t // wide * cols + t % wide * st) // 32 for t in range(32)}); assert (c['t_sectors'], c['t_set_accesses']) == (hand, line), (k, hand, line, c); pat.append([cols, wide, st, hand])
LA = [('x + y + z', 'packed', 'packed, all three'), ('x + y + z', 'three arrays', 'three arrays, all three'), ('only x', 'packed', 'packed, only x'), ('only x', 'three arrays', 'three arrays, only x')]
used = [v for g in ('every', 'size', 'layout', 'lookup', 'stretched', 'blocks', 'torch') for v in T[g].values()] + [list(c) for c in zip(*pz)]; spread = max((max(v) - min(v)) / min(v) for v in used)
_l = lambda k: n0(mid('layout', k)); V = {'l3p': _l('packed, all three'), 'l3a': _l('three arrays, all three'), 'tc': n0(tc), 'tr': n0(tr), 'tt': n0(tt), 'r': f1(tr / tc), 'hr': n0(hr), 'hc': n0(hc), 'ns': n0(mid('near', 'shared memory, 6 thread blocks per SM')), 'nl': n0(mid('near', 'L1 cache, 6 thread blocks per SM')), 'tb': n0(mid('blocks', BL[3][0])), 'rq': n0(reads), 'sqc': n0(sc['t_sectors']), 'sqr': n0(sr['t_sectors']), 'npat': str(len(pat)),
     'cyr': n0(sr['sm__cycles_elapsed']), 'sr': f1(shapes['4000 x 65536'][1] / shapes['4000 x 65536'][0]), 'p0': n0(mid('torch', 'PyTorch, x.sum(0), the columns')), 'p1': n0(mid('torch', 'PyTorch, x.sum(1), the rows')), 'l1p': n0(mid('layout', 'packed, only x')), 'l1a': n0(mid('layout', 'three arrays, only x')), 'l4': n0(mid('layout', 'fourth place empty, all three')),
     's20': f1(fac[1 << 20]), 's22': f1(fac[1 << 22]), 's26': f1(fac[1 << 26]), 'j8': f1(lw[8][2] / lw[8][1]), 'j1': f1(lw[1][2] / lw[1][1]), 'cc': copy.split('.')[0], 'spread': f'{100 * spread:.0f}', 'date': '27 December 2026',
     'o1': n0(mid('torch', 'ours, columns, one thread each')), 'o2': n0(mid('torch', 'ours, rows, one thread each')), 'o3': n0(mid('torch', 'ours, rows, one thread block each'))}
l2one = mid('more_speed', 'read, pieces used of each line: 1, jumps of 32'); B1 = C['blocks']['256 rows x 1 columns']; TICKS = 2.9e9   # the clock while the rows ran: out/more_clock.txt, 2.92 to 2.97 thousand million
CK = {b: mid('more_clock', f'blocks of {b}, thousand million cycles per second') for b in (1024, 512, 256, 128)}; CK.update({b: sum(CK.values()) / 4 for b in (64, 32)})
V.update({'b1024': GB(C['more_rows']['thread blocks of 1024'][L2]), 'k128': n0(mid('more_rows', 'thread blocks of 128')), 'bst': GB(B1[ST]), 'l2one': f1(l2one), 'l2onex': f'{l2one:.2f}', 'l2bothone': f"{mid('more_speed', 'read and write, one piece of each line'):.2f}", 'bneed': n0(17.2 / round(l2one, 1) * 1e3), 'f8': n0(mid('more_far', '16000 columns, every 8')), 'f8s': n0(mid('more_far', '1000 columns, every 8')), 'f8x': n0(round(16 * mid('more_far', '1000 columns, every 8'), -1)), 'k256r': n0(mid('more_rows', 'thread blocks of 256')), 'ckrange': '%.2f to %.2f' % (min(CK.values()), max(CK.values())),
    'sortsay': ' Sorting the list first helps a lot: the same numbers of the first case, ' + n0(mid('more_sorted', 'sorted')) + ' µs in place of ' + n0(mid('more_sorted', 'by chance')) + ' (without the time for sorting; and the results then come in the order of the sorted list).', 'blook': f1(B1['t_set_accesses'] / 170 / 1e6), 'blookus': n0(round(B1['t_set_accesses'] / 170 / TICKS * 1e5) * 10),
    'bread': n0(mid('more_bias', '256 x 1, only read')), 'bwrite': n0(mid('more_bias', '256 x 1, only write')), 'l2both': f"{mid('more_speed', 'read and write, neighbours'):.2f}", 'l2w': f"{mid('more_speed', 'write, neighbours'):.2f}", 'l2two': f"{mid('more_speed', 'read, pieces used of each line: 2, jumps of 16'):.2f}", 'l2four': f"{mid('more_speed', 'read, pieces used of each line: 4, jumps of 8'):.2f}",
    'm5c': n0(mid('more_small', '512 x 512, columns')), 'm5r': n0(mid('more_small', '512 x 512, rows')), 'm5t': n0(mid('more_small', '512 x 512, rows together')), 'qa': n0(mid('more_points', 'by chance, three arrays')), 'qp': n0(mid('more_points', 'by chance, packed')), 'qf': n0(mid('more_points', 'by chance, fourth place empty')),
    'i256': n0(lw[256][1]), 'k256': n0(lw[256][2]), 'tsi': n0(mid('more_tables', 'table of 33 MB, in order')), 'tsc': n0(mid('more_tables', 'table of 33 MB, by chance'))})
R_BYTES = 1048576000; tr_ = lambda cells, on=0: f'<tr{" class=on" if on else ""}>' + ''.join(cells) + '</tr>'; n = lambda v: f'<td class="n">{v}</td>'; t = lambda v: f'<td>{v}</td>'
nth = {1: 'every number', 2: 'every 2nd', 4: 'every 4th', 8: 'every 8th', 16: 'every 16th'}; pc = {1: '8 of 8', 2: '4 of 8', 4: '2 of 8', 8: '1 of 8', 16: '1 of 8'}
SH = {'16384 x 16000': '16,384 × 16,000', '65536 x 4000': '65,536 × 4,000', '4000 x 65536': '4,000 × 65,536', '1024 x 256': '1,024 × 256'}
def shape_rows():
    r = []
    for s in SH:
        R, K = map(int, s.split(' x '))
        for w, cnt, turns, L in (('columns', K, R, 1), ('rows', R, K, 32)): b = -(-cnt // 256); per = -(-b // 170); c = S[f'{s}, {w}']; r.append(tr_(['<td style="white-space:nowrap">' + SH[s] + '</td>', '<td style="white-space:nowrap">one per ' + w[:-1] + '</td>', n(n0(b)), n(n0(per * 8 * turns * (L if L == 32 else 2.2))), n(n0(c['sm__cycles_elapsed'])), n(n0(mid('shapes', f'{s}, {w}')) if R > 2000 else f1(mid('shapes', f'{s}, {w}')))]))
    return '\n'.join(r)
US = lambda t: t / TICKS * 1e6; bill = lambda rows: '\n'.join(tr_([t(k)] + [n(f'<b>{n0(x)}</b>' if k != 'far places for one read' and (k[:4] == '<b>m' or isinstance(x, (int, float)) and k[:4] == 'door' and x == max(r[i] for q, r in rows if q[:4] == 'door')) else x if isinstance(x, str) else n0(x)) for i, x in enumerate(v)]) for k, v in rows)
d1 = R_BYTES / 1.7e6; two_ = 2 * 1.073741824e9; lo = round(l2one, 1)
ROWS = {'bill': bill([('door 1', [d1] * 3), ('door 2', [R_BYTES / 7e6, R_BYTES / lo / 1e6, R_BYTES / 7e6]), ('door 3', [US(8 * 16384 * 2.2), US(4096000), US(97 * 8 * 62.5 * 2.2)]), ('at least: the largest line', [d1, US(4096000), d1]), ('far places for one read', ['1', '32', '1']), ('<b>measured</b>', [tc, tr, tt])]),
    'bill2': bill([('door 1', [two_ / 1.7e6] * 2), ('door 2', [two_ / 7e6, 17.2e3 / lo]), ('door 3', [US(49345 * 6.6), US(49345 * 66.2)]), ('at least: the largest line', [two_ / 1.7e6, 17.2e3 / lo]), ('far places for one read', ['1', '32']), ('<b>measured</b>', [mid('blocks', BL[0][0]), mid('blocks', BL[3][0])])]),
    'far': '\n'.join(tr_([t(a), n(k), n(('at least ' if '008' in a else '') + n0(US(8 * r * k))), n(n0(mid('more_far', c)))]) for a, k, r, c in (('16,000 columns', 32, 16000, '16000 columns, every 1'), ('16,016 columns', 16, 16016, '16016 columns, every 1'), ('16,008 columns', 8, 16008, '16008 columns, every 1'), ('16,000 columns, every 8th number', 32, 2000, '16000 columns, every 8'))),
    'quarters': '\n'.join(tr_([t(f'{q} quarter' + 's' * (q > 1)), n(f1(mid('more_quarters', f'32 lines, {q} quarters')))]) for q in (1, 2, 3, 4)),
    'every': '\n'.join(tr_([t(nth[j]), n(pc[j]), n(MB(C['every'][big + str(j)][RD])), n(n0(least(min(j, 8) * W))), n(n0(mid('every', big + str(j))))]) for j in ev),
    'blocks': '\n'.join(tr_([t(b), n(pieces(a, p)), n(GB(C['blocks'][a][L2])), n(n0(mid('blocks', a)))]) for a, b, c, p in BL),
    'layout': '\n'.join(tr_([t(a), t(b), n(MB(C['layout'][c][RD])), n(n0(least(W if c == 'three arrays, only x' else 3 * W))), n(n0(mid('layout', c)))]) for a, b, c in LA),
    'size': '\n'.join(tr_([n(n0(s[0])), n(n0(s[1]) if s[1] > 20 else f1(s[1])), n(MB(s[3])), n(n0(s[2]) if s[2] > 20 else f1(s[2])), n(MB(s[4])), n(f1(s[2] / s[1]))]) for s in sz if s[0] in (1 << 20, 1 << 22, 1 << 24, 1 << 26)),
    'lookup': '\n'.join(tr_([n(n0(w)), n(MB(lw[w][3])), n(n0(lw[w][1])), n(MB(lw[w][4])), n(n0(lw[w][2]))]) for w in (1, 8, 256)), 'lookall': '\n'.join(tr_([n(n0(w)), n(MB(lw[w][3])), n(n0(lw[w][1])), n(MB(lw[w][4])), n(n0(lw[w][2])), n(f1(lw[w][2] / lw[w][1]))]) for w in WI),
    'stretched': '\n'.join(tr_([t(b), n(s), n(GB(C['stretched'][a][RD])), n(n0(mid('stretched', a)))]) for a, b, s in (('stretched, step of a row 0', 'stretched', '0'), ('written out, step of a row 1024', 'written out', '1,024'))),
    'rowblocks': '\n'.join(tr_([n(n0(b)), n(n0(-(-(16384 // b) // 170) * (b // 32) * 16000 * 32)), n(n0(-(-(16384 // b) // 170) * (b // 32) * 16000 * 32 / CK[b] / 1e3)), n(n0(mid('more_rows', f'thread blocks of {b}'))), n(GB(C['more_rows'][f'thread blocks of {b}'][L2]))]) for b in (1024, 512, 256, 128, 64, 32)),
    'smalls': '\n'.join(tr_([t(a.replace(' x ', ' × '))] + [n(f1(mid('more_small', f'{a}, {w}'))) for w in ('columns', 'rows', 'rows together')]) for a in ('1024 x 256', '512 x 512', '256 x 1024')),
    'apart': '\n'.join(tr_([n(a), n(32), n(f1(mid('lines', f'32 pieces in {a} lines')))]) for a in (8, 16, 32)),
    'shapes': shape_rows(), 'lines': '\n'.join(tr_([n(a)] + [n(f1(mid('lines', f'{a} lines, {b} numbers apart'))) for b in (256, 1056, 16000)]) for a in (1, 2, 4, 8, 16, 32))}
# ---- the green notes of the Advanced tab: src/rtx5090/out.txt, one program start
def notes():
    o = read('../rtx5090/out.txt'); g = lambda p: re.search(p, o); f = lambda p: float(g(p)[1])
    caps = {int(a): float(b) for a, b in re.findall(r'cap (\d+): (\d+) us', o)}; assert len(caps) == 8
    asy = lambda b, w: [float(x) for x in re.search(rf'blocks +{b}, +{w} FMAs per tile: plain (\d+) us, cp.async 1 stage (\d+), 2 stages (\d+)', o).groups()]
    a1, a8, own1 = asy(170, 256), asy(1360, 256), asy(1, 64); mh = lambda b: [float(x) for x in re.search(rf'tiles 1024, blocks {b}: sync ([\d.]+) us, async2 ([\d.]+)', o).groups()]; m1, m8 = mh(1), mh(1360)
    con = {int(a): float(b) for a, b in re.findall(r'constant memory, +(\d+) different addresses per warp: ([\d.]+) us', o)}; cp = {int(k): [float(x) for x in v] for k, *v in re.findall(r'cudaMemcpyAsync +(\d+) KiB: pageable call returns after +([\d.]+) of +([\d.]+) us; pinned +([\d.]+) of +([\d.]+)', o)}
    s32, ga = f(r'stride 32 floats +([\d.]+) us'), f(r'gather[^\n]*? +([\d.]+) us'); assert 'cudaErrorInvalidValue' in o and s32 < ga and a1[2] < a1[0]
    return {'gather': f'4,194,304 reads, once with a stride of 32 floats and once by chance over 1 GB. Both fetch 32 sectors per read of a warp. The first took {n0(s32)} &micro;s, the second {n0(ga)}. So the sectors decide the bytes, and the order in which they are asked for decides how fast they come. On this card sectors per read are the first number to look at, not the only one.',
        'caps': ', '.join(f'{k}: {n0(v)}' for k, v in caps.items()).replace('32:', 'a cap of 32:', 1) + ' &micro;s', 'capx': n0(caps[32] / min(caps.values())),
        'const': f'the same number of reads took {n0(con[1])} &micro;s when all lanes read one address, and {n0(con[32])} when each lane read its own',
        'async': f'Each block walks over its own tiles of 4,096 bytes, with 256 multiply-adds per thread and tile. With 170 blocks, one on each SM, the plain loop took {n0(a1[0])} &micro;s, one buffer with <code>LDGSTS</code> {n0(a1[1])}, and two stages {n0(a1[2])}. With 1,360 blocks, 8 on each SM, plain took {n0(a8[0])} and two stages {n0(a8[2])}: the other blocks already fill the waiting time. The two kernels of this page, run as they are, with 1,024 tiles: one block, synchronous {n0(m1[0])} and two stages {n0(m1[1])} &micro;s; 1,360 blocks, {n0(m8[0])} and {n0(m8[1])}. So asynchronous copies are not faster by themselves: measure.',
        'copies': f'When does <code>cudaMemcpyAsync</code> return? From pageable memory, 1 MB (1,024 &times; 1,024 bytes): after {n0(cp[1024][0])} of {n0(cp[1024][1])} &micro;s; 64 MB: after {n0(cp[65536][0])} of {n0(cp[65536][1])}. From pinned memory it returned after {f1(cp[65536][2])} &micro;s at 64 MB, while the copy took {n0(cp[65536][3])}. So a pageable copy keeps the processor busy for half of its time or more, and a pinned one hardly at all.'}
if len(sys.argv) > 1:
    N = notes()
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('ROWS', ROWS, 0), ('N', N, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], s)
        sys.stdout.write(s)
else:
    data = dict(puzzle=[tc, tr, tt], size=[[s[0], round(s[1], 2), round(s[2], 2), s[3], s[4]] for s in sz], look=[[x[0], int(x[1] + .5), int(x[2] + .5)] for x in lk], pattern=pat, near=[mid('near', 'shared memory, 6 thread blocks per SM'), mid('near', 'L1 cache, 6 thread blocks per SM')])
    open(H + '/../parts/50_js_rm_data.js', 'w').write('// written by src/lesson7/fill.py from the recorded runs; do not edit by hand\nwindow.RMD=' + json.dumps(data, separators=(',', ':')) + ';\n'); print({k: V[k] for k in V})
