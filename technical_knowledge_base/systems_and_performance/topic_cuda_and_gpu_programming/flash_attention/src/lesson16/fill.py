"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_fa_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value),
@@FILE name@@ (a program of this folder), @@PART n@@ (a piece of flash's loop) and @@PY loop@@ filled in. Stops if a run no longer supports a statement of the text."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
n0 = lambda x: f'{x:,.0f}'; n1 = lambda x: f'{x:,.1f}'; n2 = lambda x: f'{x:,.2f}'
def mid(v): v = sorted(map(float, v)); assert len(v) == 3, v; return v[1]
V, OUT = {}, {}; LEAST = 66560 * 2 * 64 ** 3 * 2 / 257e12 * 1e6; assert n0(LEAST) == '272'
# ---- the page's programs: three starts of flash, of plain, of puzzle.py
P = read('out/page.txt'); S = [x.strip() for x in re.split(r'^start \d\n', P, flags=re.M)[1:]]; assert len(S) == 9 and P.count(' 0 wrong') == 6; F9, L9, Z9 = S[:3], S[3:6], S[6:]
OUT['page'] = '$ ./flash\n' + F9[0]; OUT['puzzle'] = '$ python puzzle.py\n' + Z9[0]; pick = lambda t, k: mid(re.findall(rf'^{re.escape(k)} +(\d+) us', '\n'.join(t), re.M))
for i, k in enumerate(('scores = Q @ K / 8', 'hide later places', 'shares = softmax', 'out = shares @ V', 'all four')): V[f'p{i + 1}'] = n0(pick(L9, k))
for i, w in enumerate((1283, 632, 1895, 661, 4471)): assert w < float(V[f'p{i + 1}'].replace(',', '')) < 1.2 * w, i
x = [float(q) for q in re.findall(r'(\d+) us', Z9[0])]; V['pz x'] = n0(x[0] / x[1]); V['pz a'] = n0(x[0]); assert ' 17 MB' in Z9[0]
OUT['cpu'] = '$ python online.py\n' + read('out/cpu.txt'); assert 'largest difference 2.98' in OUT['cpu'] and '262144 of 16777216' in OUT['cpu']
W = re.findall(r'^turn (\d) \| keys.*?largest ([\d.]+) \| factor ([\d.]+) \| sum ([\d.]+)', read('out/watch.txt'), re.M); assert len(W) == 3 and W[1][1:3] == ('3.6123', '0.1897') and W[0][1:] == ('1.9499', '0.0000', '11.0348') and W[1][3] == '6.7684'
V['watch rows'] = '\n'.join(f'<tr{" class=on" if t == "1" else ""}><td>{int(t) + 1}, keys {int(t) * 64} to {int(t) * 64 + 63}</td><td class="n">{a}</td><td class="n">{f if t != "0" else "0"}</td><td class="n">{s}</td></tr>' for t, a, f, s in W)
assert '0 errors' in read('out/memory.txt')
# ---- all kernels in one program: M[places][name] = (us, largest difference, off by more than 0.02, all)
R = {}
for T, k, u, d, w, n in re.findall(r'^(\d+) \| (.+?) \| ([\d.]+) us \| largest difference (\S+) \| middle one \S+ \| above 0.02: (\d+) of (\d+)$', read('out/measure.txt'), re.M): R.setdefault((int(T), k), []).append((float(u), d, int(w), int(n)))
M = {k: (mid([x[0] for x in v]), *v[0][1:]) for k, v in R.items()}; m = lambda k, T=4096: M[T, k][0]
FL, AL, TA, BA, FF, WI, WH, LO, PL = 'flash', 'flash, no tile left out', 'flash, the mask as a table', 'WRONG: flash without the correction', 'flash, longest first', 'flash_wide', 'flash_wide, last queries first, head after head', 'flash_wide, longest first', 'plain, four kernels'; TQ, TX, T64, T256 = 'TEST, wrong results: a quarter of the dealing', 'TEST, wrong results: no exp', 'TEST: 64 threads, 32 queries for each warp', 'TEST: 256 threads, 16 queries for each warp'; PF, PE, PC = 'PyTorch flash', 'PyTorch efficient', 'PyTorch cuDNN'; IC, NM, MT = ', is_causal', ', no mask', ', mask tensor'
assert all(v[2] == 0 for (T, k), v in M.items() if 'WRONG' not in k and 'wrong' not in k and NM not in k) and M[64, BA][2] == 0 and M[4096, FL][3] == 8388608
for a, k in (('flash', FL), ('all', AL), ('table', TA), ('wide', WI), ('long', LO), ('ffirst', FF), ('head', WH), ('quarter', TQ), ('noexp', TX), ('t64', T64), ('t256', T256), ('plain', PL), ('torch', PF + IC)): V['m ' + a] = n0(m(k)); V['s ' + a] = n0(100 * LEAST / m(k) * (535 / 272 if k == PL else 1))
V |= {'d long': n0(float(V['m long']) - float(V['m torch'])), 't more': n0(m(TA) - m(AL)), 'k long': n0(m(LO, 1024)), 'k wide': n0(m(WI, 1024)), 'k flash': n0(m(FL, 1024))}; assert m(LO) / m(PF + IC) < 1.06 and m(FF) < .87 * m(FL) and m(TQ) < .6 * m(FL) and m(TX) > .97 * m(FL) and m(T64) < 1.03 * m(WI) and m(T256) > m(FL) and m(PE + MT) > m(PE + NM) and m(PF + IC, 64) > m(FL, 64) and abs(m(WH) / m(WI) - 1) < .03
V |= {'d flash': M[4096, FL][1], 'd torch': M[4096, PF + IC][1], 'd plain': M[4096, PL][1], 'x flash': n1(m(PL) / m(FL)), 'x all': n1(m(PL) / m(AL)), 'x torch': n1(m(FL) / m(PF + IC)), 'bad pc': n0(100 * M[4096, BA][2] / M[4096, BA][3]), 'bad max': M[4096, BA][1], 'e table': n0(m(PE + MT)), 'save all': n0(100 * (1 - m(FL) / m(AL)))}
rd = re.findall(r'(0\.\d{4})', read('out/rounded.txt')); V['d round'] = rd[1]; assert rd[0] == V['d flash'] and rd[1] == V['d torch']
one = lambda x: n1(x) if x < 100 else n0(x); assert abs(pick(F9, 'flash:') / m(FL) - 1) < .02
V['size rows'] = '\n'.join(f'<tr><td class="n">{T:,}</td><td class="n">{T * T * 32 * 4 / 1e6:,.1f} MB</td><td class="n">{one(m(PL, T))}</td><td class="n">{one(m(FL, T))}</td><td class="n">{one(m(PF + IC, T))}</td></tr>'.replace('.0 MB', ' MB') for T in (64, 1024, 4096)); assert m(PL, 64) / m(FL, 64) < m(PL, 1024) / m(FL, 1024) < m(PL) / m(FL)
V['mask rows'] = '\n'.join(f'<tr{" class=on" if k == PF else ""}><td>{n}</td><td class="n">{n0(m(k + IC))}</td><td class="n">{n0(m(k + MT)) if k != PF else "refuses it"}</td><td class="n">{n0(m(k + NM))}</td></tr>' for n, k in (('flash', PF), ('efficient', PE), ('cuDNN', PC))); assert m(PE + MT) > 1.8 * m(PE + IC) and m(PC + MT) > 2 * m(PC + IC)
V['adv rows'] = '\n'.join(f'<tr{" class=on" if k == FL else ""}><td>{html.escape(n)}</td>' + ''.join(f'<td class="n">{one(m(k, T)) if (T, k) in M else "–"}</td>' for T in (64, 1024, 4096)) + f'<td class="n">{M[4096, k][1] if NM not in k else "–"}</td></tr>' for n, k in ((PL, PL), (FL, FL), (AL, AL), (TA, TA), (BA, BA), (FF, FF), (WI, WI), (WH, WH), (LO, LO), *((f'{b}{c}', f'{b}{d}') for b in (PF, PE, PC) for c, d in ((', is_causal=True', IC), (NM, NM), (', table', MT)) if (4096, b + d) in M)))
assert m(WI, 1024) > m(FL, 1024) and abs(m(PF + IC, 1024) / m(PF + NM, 1024) - 1) < .02
# ---- counters and samples, in the order in which measure.py launches them
U = {'byte': 1, 'Kbyte': 1e3, 'Mbyte': 1e6, 'Gbyte': 1e9}
def launches(n):
    out = []
    for l in read(n).split('\n'):
        if q := re.match(r' +(sm\w*__\S+|dram__\S+|l1tex__\S+?) +(?:(\S+) +)?([\d,.]+)$', l): out[-1][1][re.sub(r'\.\w+$', '', q[1]).split('__')[1].replace('pcsamp_warps_issue_stalled_', '')] = float(q[3].replace(',', '')) * U.get(q[2], 1)
        else: out.append((l.strip(), {}))
    return out
B = launches('out/bytes.txt'); I = launches('out/waits.txt'); ours = [FL, AL, TA, BA, FF, WI, WH, LO, PF + IC, PF + NM]; assert len(I) == 10, len(I); C = {k: x[1] for k, x in zip(ours, I)}
at = next(i for i, (n, _) in enumerate(B) if n.startswith('hide')); pl = [x[1] for x in B[at - 1:at + 3]]; assert 'gemm' in B[at - 1][0] and 'gemm' in B[at + 2][0] and B[at + 1][0].startswith('softmax'); V |= {'pr': n2(sum(x['bytes_op_read'] for x in pl) / 1e9), 'pw': n2(sum(x['bytes_op_write'] for x in pl) / 1e9)}; assert n1(sum(x['bytes_op_read'] + x['bytes_op_write'] for x in pl) / 1e9) == '7.5'
fb = [x for x in B if re.match(r'flash|void pytorch_flash', x[0])]; assert len(fb) == 10 and all(a[0][:20] == b[0][:20] for a, b in zip(fb, I)); Y = {k: x[1] for k, x in zip(ours, fb)}; L2 = 'm_xbar2l1tex_read_bytes'
V |= {'fr': n0(Y[FL]['bytes_op_read'] / 1e6), 'fl2': n2(Y[FL][L2] / 1e9), 'l flash': n2(Y[FL][L2] / 1e9), 'l all': n2(Y[AL][L2] / 1e9), 'l table': n2(Y[TA][L2] / 1e9)}; V['l more'] = n2(float(V['l table']) - float(V['l all'])); assert V['fr'] == '50' and V['fl2'] == '1.11' and .52 < (Y[TA][L2] - Y[AL][L2]) / 1e9 < .58
SH, BU, LG = 'short_scoreboard', 'math_pipe_throttle', 'long_scoreboard'; MI = 'mio_throttle'; tot = {k: x['pcsamp_sample_count'] for k, x in C.items()}; pc = lambda k, r: 100 * sum(C[k][q] for q in ((SH, MI) if r == SH else (r,))) / tot[k]   # of all samples; waits for dealing or a shuffle: short_scoreboard + mio_throttle
V['wait rows'] = '\n'.join(f'<tr{" class=on" if k == FL else ""}><td>{n}</td><td class="n">{n0(pc(k, SH))} %</td><td class="n">{n0(pc(k, BU))} %</td><td class="n">{n0(m(k))}</td></tr>' for n, k in (('our <code>flash</code>', FL), ('our <code>flash_wide</code>', WI), ('the same, longest first (below)', LO), ("PyTorch's flash", PF + IC))); assert pc(FL, SH) > 55 and pc(PF + IC, SH) < 3 and pc(PF + IC, BU) > 50 and pc(WI, SH) < pc(FL, SH) / 2.5 and m(WI) < .8 * m(FL)
V |= {'i flash': n0(C[FL]['inst_executed'] / 1e6), 'i torch': n0(C[PF + IC]['inst_executed'] / 1e6), 'i long': n0(C[LO]['inst_executed'] / 1e6), 'lg all': n0(pc(AL, LG)), 'lg table': n0(pc(TA, LG)), **{'act ' + a: n0(100 * C[k]['cycles_active'] / C[k]['cycles_elapsed']) for a, k in (('flash', FL), ('wide', WI), ('head', WH), ('long', LO), ('ffirst', FF), ('torch', PF + IC))}, 'tick torch': n2(C[PF + IC]['cycles_active'] / 1e6)}; assert C[TA][LG] > 4 * C[AL][LG]
V['adv counts'] = '\n'.join(f'<tr{" class=on" if k == FL else ""}><td>{html.escape(k)}</td><td class="n">{n2(Y[k][L2] / 1e9)}</td><td class="n">{n0(C[k]["inst_executed"] / 1e6)}</td><td class="n">{n2(C[k]["cycles_active"] / 1e6)}</td><td class="n">{n2(C[k]["cycles_elapsed"] / 1e6)}</td><td class="n">{n0(tot[k])}</td><td class="n">{n0(C[k][SH])}</td><td class="n">{n0(C[k][MI])}</td><td class="n">{n0(C[k][BU])}</td><td class="n">{n0(C[k][LG])}</td></tr>' for k in ours)
bd = read('out/build.txt'); rg = lambda f: re.search(rf"'_Z\d+{f}PK[^']*'[\s\S]*?Used (\d+)", bd)[1]; V |= {'rg flash': rg('flash'), 'rg wide': rg('flash_wide')}; assert 65536 // (128 * (int(rg('flash')) + 7) // 8 * 8) in (3, 4) and '24576 bytes smem' in bd
assert int(V['act wide']) < 82 and int(V['act head']) < 82 and int(V['act long']) > 94
q = re.search(r'^flash \|.*?\(ldmatrix\) (\d+) %.*?shuffles.*?(\d+) %.*?special.*?(\d+) %', read('out/reasons.txt'), re.M); assert '| dealing (ldmatrix) 45 % | special functions (exp, division) 38 %' in read('out/reasons.txt'); V |= {'r deal': q[1], 'r shuf': q[2], 'r exp': q[3]}; assert int(q[1]) > 70 and int(q[3]) < 5
f_ = read('out/facts.txt'); assert 'is_causal=True | aten::_scaled_dot_product_flash_attention' in f_ and 'table | aten::_scaled_dot_product_efficient_attention' in f_ and f_.count('[0.0, 0.0, 0.0]') == 2 and 'starts at -1e+30: the same as the usual softmax' in f_ and 'starts at -inf: nan' in f_
hd = re.findall(r'^(\d+) heads, (\d+) thread blocks \| head by head ([\d.]+) us \| longest first ([\d.]+) us', read('out/heads.txt'), re.M); assert len(hd) == 4 and float(hd[2][2]) > 1.3 * float(hd[1][2]) and float(hd[3][3]) < 1.2 * float(hd[1][3]); V['heads rows'] = '\n'.join('<tr>' + ''.join(f'<td class="n">{x}</td>' for x in r) + '</tr>' for r in hd)
V['fk name'] = 'pytorch_flash::' + re.search(r'flash_fwd_kernel<\w+<64, 128, 128, 4', I[8][0])[0]
# ---- Your turn, from check_listings.py
Q = read('out/listings.txt') if os.path.exists(f'{H}/out/listings.txt') else ''; g = lambda r: (re.search(r, Q) or [0, '000'])[1]
V |= {'t py': g(r'turn 1a.*?largest difference ([\d.]+)'), 't 256': g(r'turn 1b.*?largest difference ([\d.e-]+)'), 't bad': g(r'turn 2 .*?checked, (\d+) wrong'), 't all': n0(float(g(r'turn 3 .*?flash: (\d+) us'))), 't flash': g(r'flash\.cu \|.*?flash: (\d+) us')}
if 'e-' in V['t 256']: V['t 256'] = f'{float(V["t 256"]):.7f}'
if '.' in V['t py']: V['t py'] = f'{float(V["t py"]):.1f}'
FILES = {n: read(n) for n in ('flash.cu', 'plain.cu', 'online.py', 'flash_wide.cu')}
def part(k):
    s = FILES['flash.cu']; s = s[s.index('  float most[2]'):s.index('const int heads')].rstrip(); s = s[:s.rindex('}')].rstrip()
    a = ['  float most[2]', '    float4 got_k[4]', '    float s[8][4]', '    float now[2]', '    for (int r = 0; r < 2; r++) {', '    float add[2]', '    #pragma unroll\n    for (int n = 0; n < 4; n++) {                       // 6.', '  for (int n = 0; n < 8; n++)                           // divide']
    at = [s.index(x) for x in a] + [len(s)]; assert at == sorted(at) and at[0] == 0; t = s[at[int(k)]:at[int(k) + 1]].rstrip()
    return re.sub(r' {3,}//', '  //', t)
if len(sys.argv) > 1:
    for fn_ in sys.argv[1:]:
        s = open(fn_).read(); e = lambda x: html.escape(x, quote=False); lp = FILES['online.py']; lp = lp[lp.index('query = '):lp.index('right =')].rstrip().replace('\n\n', '\n')
        for t, fn in (('OUT', OUT.__getitem__), ('FILE', FILES.__getitem__), ('PART', part), ('PY', lambda _: lp)): s = re.sub(rf'@@{t} ([^@]+)@@', lambda k: e(fn(k[1])), s)
        s = re.sub(r'@@V ([^@]+)@@', lambda k: V[k[1]] if '<' in V[k[1]] and k[1] != 'fk name' else e(V[k[1]]), s).replace('class=on>', 'class="on">'); sys.stdout.write(s.replace('@@READING@@', '31 min, plus 22 in closed asides.'))
else:
    w = {n: [pc(k, SH), pc(k, BU)] for n, k in (('flash', FL), ('wide', WI), ('long', LO), ('torch', PF + IC))}
    open(H + '/../parts/50_js_fa_data.js', 'w').write('// written by src/lesson16/fill.py from the recorded runs; do not edit by hand\nwindow.FAD=' + json.dumps(dict(us={'plain': m(PL), 'all': m(AL), 'flash': m(FL), 'wide': m(WI), 'torch': m(PF + IC)}, waits=w), separators=(',', ':')) + ';\n')
