"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_fb_data.js. With files: prints them with @@OUT name@@ (real output, as text),
@@V name@@ (one value), @@FILE name@@ (a program of this folder), @@KERNEL file:name@@ (one kernel), @@LOOP file:name@@ (the loop over the words of a kernel) and @@PART several.cu@@ (its loop over the vectors) filled in. Stops if a run no longer supports a statement of the text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
starts = lambda n: re.split(r'^start \d\n', read(n), flags=re.M)[1:]
V, OUT, N = {}, {}, 1 << 30
# ---- the page's program
P = read('out/page.txt'); us = {k: mid(re.findall(rf'^{k} +(\d+) us', P, re.M)) for k in ('times32', 'times4', 'times4_wide')}
assert P.count('wrong: 0 ') == 9; OUT['page'] = '$ ./four_bits\n' + starts('out/page.txt')[0].strip()
m = re.search(r'times4_wide .*weights: ([\d.]+) off, of ([\d.]+)', P); V |= {'moved': m[1], 'usual': m[2], 'moved pc': n0(100 * float(m[1]) / float(m[2]))}
# ---- all sizes of a weight
Z = {}
for k, mb, t in re.findall(r'^(.+?) +\| MB +([\d.]+) \| least +[\d.]+ \| us +([\d.]+)', read('out/bits.txt'), re.M): Z.setdefault(k, [float(mb), []])[1].append(t)
Z = {k: (mb, mid(t)) for k, (mb, t) in Z.items()}; least = lambda k: Z[k][0] / 1.7
U = {32: us['times32'], 16: Z['16 bits'][1], 8: Z['8 bits'][1], 4: us['times4_wide']}; assert abs(U[32] / Z['32 bits'][1] - 1) < .01 and abs(U[4] / Z['4 bits'][1] - 1) < .01
V |= {'us 32': n0(U[32]), 'us 4': n0(U[4]), 'us 4s': n0(us['times4']), 'x 4': n1(U[32] / U[4]), 'x 4s': n1(U[32] / us['times4']), 'sh 4s': n0(100 * least('4 bits') / us['times4']), 'us un': n0(Z['unpack first'][1])}
sh = lambda k, t: min(100, round(100 * least(k) / t)); assert all(sh(f'{b} bits', U[b]) >= 98 for b in U)
V['bit rows'] = '\n'.join(f'<tr{" class=on" if b == 4 else ""}><td>{b} bits</td><td class="n">{by}</td><td class="n">{n0(N * by / 1e6)}</td><td class="n">{n0(least(f"{b} bits"))}</td><td class="n">{n0(U[b])}</td><td class="n">{sh(f"{b} bits", U[b])} %</td></tr>' for b, by in ((32, 4), (16, 2), (8, 1.125), (4, .625)))
V['bits list'] = ', '.join(n0(U[b]) for b in (32, 16, 8, 4)).replace(', ', ' , ').replace(' , ', ', '); g = lambda k: n1(Z[f'GPT, {k}'][1]); V |= {'gpt 32': g('32 bits'), 'gpt 4': g('4 bits'), 'gpt 0': g('nothing')}
# ---- the counters
text_fix = lambda s: s.replace(' void group', ' group')
UN = {'byte': 1, 'Kbyte': 1e3, 'Mbyte': 1e6, 'Gbyte': 1e9, 'inst': 1, 'cycle': 1, '': 1}
def counters(text):
    out = []
    for l in text.split('\n'):
        if '::' in l or re.match(r'^ [a-z]\w*(<.*>)? ?\(\d', l) or re.match(r'^ [a-z]\w*(<.*>)?\(', l): out.append((re.match(r' (\w+(?:<[^>]*>)?)', l)[1], {}))
        elif q := re.match(r' (\S+)\.(?:sum|avg) +(?:([A-Za-z]+) )?([\d.,]+)$', l): out[-1][1][q[1].split('__')[1]] = float(q[3].replace(',', '')) * UN[q[2] or '']
    return [(re.sub(r'<\(int\)(\d+)>', r'<\1>', k), v) for k, v in out]
R, I, AC = 'bytes_op_read', 'inst_executed', 't_set_accesses_pipe_lsu_mem_global_op_ld'
C = {}
for k, v in counters(text_fix(read('out/counts.txt'))): C.setdefault(k, v)                  # the first launch of each kernel: the large matrix
CN = {'32 bits': 'times32', '16 bits': 'times16', '8 bits': 'times8', '4 bits, x one at a time': 'times4', '4 bits': 'times4_wide', '4 bits, group 8': 'group<8>', '4 bits, group 16': 'group<16>', '4 bits, group 64': 'group<64>', '4 bits, group 128': 'group<128>', '4 bits, group 256': 'group<256>'}
for k, c in CN.items(): assert abs(C[c][R] / 1e6 / Z[k][0] - 1) < .01, (k, C[c][R])
V |= {'in 32': n0(C['times32'][I] / 1e6), 'in 4': n0(C['times4_wide'][I] / 1e6), 'in more': n0(100 * (round(C['times4_wide'][I] / 1e6) / round(C['times32'][I] / 1e6) - 1)), 'ac 4s': n0(C['times4'][AC] / 1e6), 'ac 4': n0(C['times4_wide'][AC] / 1e6)}
turns = N / 256; V |= {'tk 4s': n0(C['times4'][AC] / turns), 'tk 4': n0(C['times4_wide'][AC] / turns)}
V['adv counts'] = '\n'.join(f'<tr{" class=on" if k == "4 bits" else ""}><td>{k}</td><td class="n">{n0(Z[k][0] - .04)}</td><td class="n">{n0(C[c][R] / 1e6)}</td><td class="n">{n0(C[c][I] / 1e6)}</td><td class="n">{n0(Z[k][1])}</td></tr>' for k, c in CN.items())
# ---- all instructions as ticks: 170 SMs, 4 in each tick; 2.9 thousand million ticks per second (lesson 7)
for b, k in ((32, 'times32'), (4, 'times4_wide')): t = round(C[k][I] / 1e6) * 1e6 / 680; V |= {f'tick {b}': n0(round(t, -2)), f'tus {b}': n0(t / 2900)}
V['used'] = '3'; assert n0(100 * (1 - C['times32'][I] / 680 / 2900 / U[32])) == n0(100 * (1 - C['times32'][I] / 680 / C['times32']['cycles_active'])) == '97'
# ---- several vectors: F[V][rows for each warp], 32 bits in F32, PyTorch in T
F, F32, T = {}, {}, {}
RV = re.findall(r'^ ?(\d+) vectors \| (simple|(\d) rows|32 bits) +\| +(\d+) us \| wrong (\d+) of (\d+)$', read('out/vectors.txt'), re.M); assert len(RV) == 3 * 39 and all(int(x[4]) == 0 and int(x[5]) == 1000 * int(x[0]) for x in RV)
for v, n, r, t, _, _ in RV: (F32 if n == '32 bits' else F).setdefault((int(v), 0 if n == '32 bits' else int(r or 1)), []).append(t)
F = {k: mid(t) for k, t in F.items()}; F32 = {k[0]: mid(t) for k, t in F32.items()}; VS = sorted({v for v, _ in F}); best = {v: min((F[v, r], r) for r in (1, 2, 4, 8)) for v in VS}
for v, *t in re.findall(r'^(\d+) vectors \| 16 bits (\d+) \| 4 bits, group 32 (\w+) \| 4 bits, group 128 (\w+)', read('out/torch.txt'), re.M): T.setdefault(int(v), []).append(t)
T = {v: [mid(x) if 'nan' not in x else None for x in zip(*t)] for v, t in T.items()}; d = lambda x: '–' if x is None else n0(x)
V |= {f'v4 {v}': n0(F[v, 1]) for v in VS} | {f'sh {v}': n0(best[v][0]) for v in VS} | {'slope': n0((F[32, 1] - F[4, 1]) / 28), 'py4 1': n0(T[1][1]), 'f32 16': n0(F32[16])}
def who(v):
    if v not in T: return '–'
    a, b = T[v][0], best[v][0]; return f'{a / b:.1f} times faster' if b < a else f'{b / a:.1f} times slower'
assert best[2][0] < 1.03 * 395 and F[3, 1] > 1.15 * F[2, 1] and best[4][0] < 1.15 * 395 and best[16][1] == 8 and best[32][1] == 4 and 'faster' in who(16) and 'slower' in who(32) and F[16, 1] > T[16][0] > F[8, 1] * .95 and max(T[v][0] for v in T if v <= 64) / min(T[v][0] for v in T) < 1.06
assert abs(best[8][0] / T[8][1] - 1) < .15 and best[16][0] < T[16][1] and all(T[v][1] > T[v][0] for v in (16, 32, 64))
V['vec rows'] = '\n'.join(f'<tr{" class=on" if v == 16 else ""}><td class="n">{v}</td><td class="n">{d(F[v, 1])}</td><td class="n">{d(best[v][0])}</td><td class="n">{d(T[v][0])}</td></tr>' for v in (1, 4, 16, 32, 64)); V |= {'py16 128': n0(T[128][0]), 'py16 256': n0(T[256][0]), 'py16 16': n0(T[16][0])}
V['adv vec'] = '\n'.join(f'<tr><td class="n">{v}</td><td class="n">{d(F32.get(v))}</td><td class="n">{d(T[v][0]) if v in T else "–"}</td><td class="n">{d(F[v, 1])}</td><td class="n">{d(T[v][1]) if v in T else "–"}</td><td class="n">{d(T[v][2]) if v in T else "–"}</td></tr>' for v in VS)
V['adv rows'] = '\n'.join(f'<tr><td class="n">{v}</td>' + ''.join(f'<td class="n">{d(F[v, r])}</td>' for r in (1, 2, 4, 8)) + '</tr>' for v in VS)
VC = {}
for k, v in counters(re.sub(r' void (four|full)', r' \1', read('out/vector_counts.txt'))): VC.setdefault(k, v)
VC = {re.sub(r'[^\w<,>]|int', '', k): v for k, v in VC.items()}; V |= {'ac 41': n0(VC['four<4,1>'][AC] / 1e6), 'ac 44': n0(VC['four<4,4>'][AC] / 1e6), 'l2 8': f"{VC['full<8>']['m_xbar2l1tex_read_bytes'] / 1e9:.1f}", 'l2 16': f"{VC['full<16>']['m_xbar2l1tex_read_bytes'] / 1e9:.1f}"}; assert float(V['l2 8']) > float(V['l2 16'])
tins = lambda v, r: round(VC[f'four<{v},{r}>'][I] / 680 / 2900); look = lambda v, r: round(136 * v / r); assert best[64][1] == 2 and tins(16, 8) > 395 and look(16, 8) < tins(16, 8) and all(look(v, r) > tins(v, r) for v, r in ((32, 4), (64, 2))) and tins(64, 2) > T[64][0]
V['bind rows'] = '\n'.join(f'<tr><td class="n">{v}</td><td class="n">{r}</td><td class="n">395</td><td class="n">{n0(17.7 * v)}</td><td class="n">{"<b>" * (v == 16)}{n0(tins(v, r))}{"</b>" * (v == 16)}</td><td class="n">{"<b>" * (v > 16)}{n0(look(v, r))}{"</b>" * (v > 16)}</td><td class="n">{n0(F[v, r])}</td></tr>' for v, r in ((16, 8), (32, 4), (64, 2))); V['over 16'] = n1(F[16, 8] / tins(16, 8))
mo = starts('out/more.txt'); assert len(mo) == 3 and all(re.findall(r'(?:wrong|unlike) (\d+)', s) == ['0'] * 20 for s in mo); o = [re.findall(r'^ 8 vectors .* (\d+) us', s, re.M) for s in mo]; V |= {f'o {n}': n0(mid(s[i] for s in o)) for n, i in (('first', 0), ('second', 1), ('last', -1))}; V['first pc'] = n0(100 * (1 - mid(s[0] for s in o) / mid(s[-1] for s in o)))
occ = lambda r, n: n0(mid(re.search(rf'{r} rows \| +{n} warps on an SM \| (\d+) us', s)[1] for s in mo)); V['occ 8'] = f'{occ(8, 4)}, {occ(8, 6)} and {occ(8, 8)}'; V['occ 4'] = f'{occ(4, 4)}, {occ(4, 8)} and {occ(4, 12)}'
al = [int(x) for f in ('vectors', 'more') for x in re.findall(r'^16 vectors \| 8 rows .* (\d+) us', read(f'out/{f}.txt'), re.M)]; print('16/8 range', min(al), max(al), file=sys.stderr); assert min(al) >= 858 and max(al) <= 1005
sv = read('out/several.txt'); assert len(re.findall(r'^16 vectors, 8 rows for each warp: \d+ us, wrong: 0 of', sv, re.M)) == 3 and abs(mid(re.findall(r'warp: (\d+) us', sv)) / best[16][0] - 1) < .12; OUT['several'] = '$ ./several\n' + starts('out/several.txt')[0].strip(); V['regs'] = re.search(r'Used (\d+) reg', read('out/several_build.txt'))[1]; assert '\n0 bytes stack' in '\n' + read('out/several_build.txt')
st = read('out/steps.txt'); q = re.search(r'training step 300 .* median ([\d.]+) .* above one half ([\d.]+) %', st); V['move'] = f'{float(q[1]) + .005:.2f}'; assert float(q[2]) == 0
# ---- group sizes
M = {int(a): float(b) for a, b in re.findall(r'^group (\d+) +\| miss of the weights +([\d.]+)', read('out/group.txt'), re.M)}; key = lambda G: '4 bits' if G == 32 else f'4 bits, group {G}'
V['group rows'] = '\n'.join(f'<tr{" class=on" if G == 32 else ""}><td class="n">{G}</td><td class="n">{.5 + 4 / G + 1e-9:.3f}</td><td class="n">{n0(least(key(G)))}</td><td class="n">{n0(U[4] if G == 32 else Z[key(G)][1])}</td><td class="n">{M[G]:.1f} %</td></tr>' for G in (16, 32, 64, 128, 256))
V |= {'gr save': n0(100 * (1 - Z[key(128)][1] / U[4])), 'miss 32': f'{M[32]:.1f}', 'miss 128': f'{M[128]:.1f}'}
L = read('out/listings.txt') if os.path.exists(f'{H}/out/listings.txt') else ''; q = re.search(r'Your turn 3.*?times4 +(\d+) us', L); V['inner'] = q[1] if q else '000'; q = re.search(r'Your turn 2.*?times4 .*?wrong: (\d+)   against the original weights: ([\d.]+) off', L); V['no8 w'], V['no8 m'] = (n0(int(q[1])), q[2]) if q else ('000', '000')
FILES = {n: read(n) for n in ('four_bits.cu', 'several.cu')}
def kernel(q):
    f, k = q.split(':'); m = re.search(r'^__global__ void ' + k + r'\([\s\S]*?^\}', FILES[f], re.M); assert m, q; return m[0]
def loop(q): return re.search(r'^  for \(int i = lane[\s\S]*?^  \}', kernel(q), re.M)[0]
def part(q): s = kernel(q + ':several'); s = s[s.index('    #pragma unroll\n    for (int v = 0'):s.index('\n  }\n  #pragma')]; return '\n'.join(l[4:] for l in s.split('\n') if '#pragma' not in l)
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read(); e = lambda x: html.escape(x, quote=False)
        for t, fn in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('KERNEL', kernel), ('LOOP', loop), ('PART', part)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda k: e(fn(k[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]], s).replace('class=on>', 'class="on">'); sys.stdout.write(s.replace('@@READING@@', '33 min, plus 14 in closed asides.'))
else:
    data = dict(us=U, ins={32: C['times32'][I] / 1e6, 4: C['times4_wide'][I] / 1e6}, v16={v: t[0] for v, t in T.items()}, v4={v: F[v, 1] for v in VS}, v4s={v: best[v][0] for v in VS})
    open(H + '/../parts/50_js_fb_data.js', 'w').write('// written by src/lesson17/fill.py from the recorded runs; do not edit by hand\nwindow.FBD=' + json.dumps(data, separators=(',', ':')) + ';\n')
