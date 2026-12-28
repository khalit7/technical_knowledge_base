"""Puts the recorded runs (out/) into the page. Without arguments: writes ../parts/50_js_wk_data.js. With files: prints them with
@@OUT name@@ (real output, as text), @@V name@@ (a value or table rows) and @@FILE name@@ (a piece of a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip()
def starts(n):                                  # the three program starts of one run, as lists of lines
    r = [p.strip().split('\n')[1:] for p in re.split(r'(?m)^(?=start \d)', read(f'out/{n}.txt')) if p.strip()]; assert len(r) == 3, n; return r
mid = lambda v: sorted(v)[len(v) // 2]; n0 = lambda x: f'{x:,.0f}'
def table(n, val=-1):                            # 'a | b | 12' lines: {(a, b): middle of the three starts}
    d = {}
    for s in starts(n):
        for l in s: q = [x.strip() for x in l.split('|')]; d.setdefault(tuple(q[:val]), []).append(float(re.search(r'[\d.]+', q[val])[0]))
    return {k: mid(v) for k, v in d.items()}
MEM, CALC, N = 1.70e12, 121e12, 67108864; V, OUT = {}, {}
# ---- times
T = {}
for s in starts('three'):
    for l in s: q = re.match(r'(.+?)\s+(\d+) us\s+(\d+) wrong', l); assert q[3] == '0', l; T.setdefault(q[1], []).append(int(q[2]))
K = dict(zip(('A', 'Ac', 'B', 'Bc', 'C', 'Cc'), ('A', 'A, own array', 'B', 'B, no barrier', 'C', 'C, sorted'))); t = {k: mid(T[v]) for k, v in K.items()}
LIM = N * 8 / MEM * 1e6; assert n0(LIM) == '316'
for k, v in t.items(): V['t' + k], V['s' + k] = n0(v), n0(100 * LIM / v)
for k in 'ABC': V['x' + k] = f'{t[k] / t[k + "c"]:.1f}'
so = table('sort'); V['so1'], V['so1s'], V['so2'], V['so2s'] = (n0(so[a, b]) for a in 'AB' for b in ('as it was', 'sorted')); assert all(abs(so[a, 'sorted'] / so[a, 'as it was'] - 1) < .02 for a in 'AB')
# ---- counters
C, cur = [], None
for l in read('out/count.txt').split('\n'):
    if re.match(r'  [abc]_\w+\(', l): cur = {}; C.append(cur)
    m = re.match(r'    (\w+__\S+)\s+(?:\S+ )?\s*([\d.,]+)\s*$', l)
    if m: cur[m[1]] = float(m[2].replace(',', ''))
C = dict(zip(K, C)); assert len(C) == 6; P = 'smsp__pcsamp_warps_issue_stalled_'; R = {k: {a[len(P):]: v for a, v in c.items() if a.startswith(P)} for k, c in C.items()}
LOOK = {k: sum(r.values()) for k, r in R.items()}; share = lambda k, r: 100 * R[k].get(r, 0) / LOOK[k]
for k, c in C.items():
    V['g' + k] = f"{c['dram__bytes_op_read.sum'] / 1e9:.2f}"; V['l' + k] = f"{c['smsp__thread_inst_executed_per_inst_executed.ratio']:.1f}"; V['w' + k] = n0(c['sm__warps_active.avg.per_cycle_active']); V['i' + k] = n0(c['smsp__issue_active.avg.pct_of_peak_sustained_active'])
    V['m' + k] = n0(c['dram__throughput.avg.pct_of_peak_sustained_elapsed']); V['b' + k] = V['r bar ' + k] = n0(share(k, 'barrier')); V['r mem ' + k] = n0(share(k, 'long_scoreboard')); V['r own ' + k] = n0(share(k, 'wait')); V['inst' + k] = n0(c['smsp__inst_executed.sum'])
    V['r next ' + k] = n0(share(k, 'no_instructions')); V['r now ' + k] = n0(share(k, 'selected')); V['r else ' + k] = n0(100 - sum(float(V[f'r {x} {k}']) for x in ('bar', 'mem', 'own', 'next', 'now'))); V['cyc' + k] = n0(c['sm__cycles_elapsed.max']); V['cycs' + k] = V['cyc' + k + 's'] = n0(100 * c['smsp__inst_executed.sum'] / 680 / c['sm__cycles_elapsed.max'])
V['looksB'] = n0(LOOK['B']); assert all(c['smsp__pcsamp_interval_cycles'] == 4096 for c in C.values()) and round(C['B']['sm__cycles_elapsed.max'] / 4096) == 1110 and abs(LOOK['B'] / (1110 * 170) - 1) < .01
assert V['gA'] == '2.15' and V['gB'] == V['gC'] == V['gAc'] == '0.27' and V['lA'] == V['lB'] == V['lCc'] == '32.0' and all(share(k, 'barrier') < .5 for k in ('A', 'C', 'Bc')) and all(float(V['w' + k]) > 26 for k in 'ABC')
# ---- outputs
sec, ker = [], None
for l in read('out/first.txt').split('\n'):
    m = re.match(r'  ([abc]_\w+\(.*?\) \(.*?\)x\(.*?\))', l)
    if m: ker = m[1]
    if 'dram__bytes' in l: sec.append((ker, re.sub(r' +', '  ', l.strip())))
OUT['first'] = '$ ncu --metrics dram__bytes_op_read.sum ./three once\n...\n' + '\n'.join(f'{sec[i][0]}\n    {sec[i][1]}' for i in (0, 2, 4)); assert 'Mbyte  268.58' in OUT['first'] and 'Gbyte  2.15' in OUT['first']
OUT['refused'] = '$ ncu --metrics dram__bytes_op_read.sum ./three once\n' + (read('out/refused.txt') if os.path.exists(H + '/out/refused.txt') else 'NOT RUN')
LN = [l for l in read('out/lines.txt').split('\n') if re.match(r'"\d+",.*"[\d-]+"$', l) and '","-","-","' in l]; cnt = {int(l.split('"')[1]): int(l.split('"')[-2]) for l in LN if l.split('"')[-2] != '-'}
OUT['lines'] = '$ nvcc -arch=sm_120 -lineinfo three.cu -o three\n$ ncu --csv --kernel-name b_slow --page source --print-source sass,cuda \\\n      --metrics smsp__pcsamp_sample_count ./three once\n...\n' + '\n'.join(LN)
if cnt: V['l35'] = n0(100 * cnt[35] / sum(cnt.values())) + ' %'; assert '__syncthreads' in read('three.cu').split('\n')[34]
else: V['l35'] = 'NOT RUN'
# ---- pieces of programs
th, ga = read('three.cu'), read('gaps.cu')
def piece(s, a, b='\n}\n'): i = s.index(a); return s[i:s.index(b, i) + 2]
F = {k: piece(th, f'__global__ void {k}(') for k in ('a_slow', 'a_cured', 'b_slow', 'b_cured', 'c_slow')}
F['gaps'] = '''// slow
prepare(batch, number);                       // the card waits
cudaMemcpy(x, batch, n * sizeof(float), cudaMemcpyHostToDevice);
model<<<n / 256, 256>>>(x, y);
cudaDeviceSynchronize();

// repaired
cudaMemcpy(x, batch, n * sizeof(float), cudaMemcpyHostToDevice);
model<<<n / 256, 256>>>(x, y);
prepare(batch, number + 1);                   // the card works
cudaDeviceSynchronize();'''
for l in ('prepare(batch, number);', 'cudaMemcpy(x, batch, n * sizeof(float), cudaMemcpyHostToDevice)', 'model<<<n / 256, 256>>>(x, y);', 'prepare(batch, number + 1);', 'cudaDeviceSynchronize()'): assert l in ga, l
F['three'] = th; F['gaps.cu'] = ga
# ---- the other runs
ba = table('barrier'); V['barrier rows'] = '\n'.join(f'<tr><td>{k[1].split()[0]}</td><td class="n">{int(k[1].split()[0]) // 32}</td><td class="n">{n0(v)} µs</td></tr>' for k, v in ba.items())
Z = {}
for s in starts('sizes'):
    for l in s: q = l.split(' | '); Z.setdefault(int(q[0]), []).append([float(x.split()[-1]) for x in q[1:]])
Z = {k: [mid([r[i] for r in v]) for i in range(3)] for k, v in Z.items()}; V['empty'] = f'{Z[N][0]:.1f}'; V['z0'], V['zt'], V['zo'] = (f'{x:.1f}' for x in Z[102400]); assert abs(Z[102400][1] - Z[102400][2]) < .15
S = {}
for s in starts('steps'):
    for l in s: q = l.split(' | '); S.setdefault(int(q[0].split()[0]), []).append([float(x.split()[-1]) for x in q[1:]])
S = {k: [mid([r[i] for r in v]) for i in range(2)] for k, v in S.items()}; bill = lambda k: (N * 36 / MEM * 1e6, LIM, k * 2 * N / CALC * 1e6)
def srow(k): b = bill(k); hi = lambda x, m: f'<td class="n">{"<b>" if x == m else ""}{n0(x)}{"</b>" if x == m else ""}</td>'; return f'<tr><td class="n">{k:,}</td><td class="n">{n0(b[0])}</td><td class="n">{n0(b[1])}</td><td class="n">{n0(b[2])}</td><td class="n">{n0(S[k][0])}</td><td class="n">{n0(S[k][1])}</td><td class="n"><b>{S[k][0] / S[k][1]:.1f}</b></td></tr>' if k != 1024 and k != 4096 else f'<tr{" class=on" if k == 1024 else ""}><td class="n">{k:,}</td><td class="n">{n0(b[0])}</td><td class="n">{n0(b[1])}</td><td class="n">{n0(b[2])}</td><td class="n">{n0(S[k][0])}</td><td class="n">{n0(S[k][1])}</td><td class="n"><b>{S[k][0] / S[k][1]:.2f}</b></td></tr>'
V['step rows'] = '\n'.join(srow(k) for k in S); V['st1024'], V['so1024'] = (n0(x) for x in S[1024]); assert n0(bill(1024)[2]) == '1,136' and n0(bill(1024)[0]) == '1,421' and all(S[k][1] >= max(bill(k)[1:]) for k in S)
B = {}
for s in starts('busy'):
    for l in s: q = re.match(r'(.+?) \| (\d+) %, ([\d.]+) W', l); B.setdefault(q[1], []).append((int(q[2]), float(q[3])))
B = {k: [mid([x[i] for x in v]) for i in (0, 1)] for k, v in B.items()}; V['p1'] = n0(B['one thread'][1]); names = {'A': 'A, at %s %% of its limit' % V['sA'], 'B': 'B, at %s %%' % V['sB'], 'C': 'C, at %s %%' % V['sC'], 'A cured': 'A repaired, at %s %%' % V['sAc'], 'B cured': 'B repaired, at %s %%' % V['sBc'], 'one thread': 'one thread on the whole card'}
V['busy rows'] = '\n'.join(f'<tr{" class=on" if k == "one thread" else ""}><td>{names[k]}</td><td class="n">{v[0]} %</td><td class="n">{n0(v[1])} W</td></tr>' for k, v in B.items()); assert all(B[k][0] == 100 for k in ('A', 'B', 'C', 'one thread'))
G = starts('gaps'); V['gslow'], V['gcured'] = (n0(mid([float(re.search(r': ([\d.]+) us', s[i])[1]) for s in G])) for i in (0, 1))
TR = {}; med = {}
for l in read('out/trace.txt').split('\n'):
    q = l.split(' | ')
    if q[1].startswith('kernel'): med[q[0]] = [int(re.search(r'\d+', x)[0]) for x in q[1:]]
    elif 'average batch' not in l: TR.setdefault(q[0], []).append([int(x) for x in re.findall(r'(\d+) to (\d+)', l)[0] + re.findall(r'(\d+) to (\d+)', l)[1]])
V['gkern'], V['gcopy'], V['ggap'], V['gshs'] = (n0(x) for x in med['slow']); V['gshc'] = str(med['cured'][3])
V['cmd'] = 'ncu --kernel-name a_slow --metrics dram__bytes_op_read.sum,\ngroup:smsp__pcsamp_warp_stall_reasons,\nsmsp__average_thread_inst_executed_per_inst_executed.ratio,\nsm__warps_active.avg.per_cycle_active,\nsmsp__inst_executed.sum,\nsmsp__issue_active.avg.pct_of_peak_sustained_active,\ndram__throughput.avg.pct_of_peak_sustained_elapsed ./three once'
for l in read('out/trace.txt').split('\n'):
    if 'average batch' in l and l.startswith('slow'): V['grec'] = n0(int(l.split()[-1]))
q, nx = TR['slow'][0], TR['slow'][1][0]; assert 0 <= q[2] - q[1] <= 5
V['batch rows'] = '\n'.join(f'<tr{" class=on" if g else ""}><td>{a}</td><td class="n">{n0(x)}</td><td class="n">{n0(y)}</td><td class="n">{n0(y - x)}</td></tr>' for a, x, y, g in (('the copy to the card', q[0], q[1], 0), ('the kernel', q[2], q[3], 0), ('nothing: the card waits for the next copy', q[3], nx, 1)))
V['two A'], V['two Ac'] = n0(2 * t['A']), n0(t['A'] + 2 * t['Ac'])
passes = set(re.findall(r'(\d+) passes', read('out/passes.txt'))); assert len(passes) == 1; V['passes'] = passes.pop()
# ---- the counterexamples of review round 1, and the pieces per read
ex = table('extra'); V['at us'], V['turns'], V['b16'] = (n0(ex[k,]) for k in ('8 counters', 'B, turns without barrier', 'A repaired, blocks of 16'))
E, cur = [], None
for l in read('out/extracount.txt').split('\n'):
    if re.match(r'  \w+\(', l): cur = {}; E.append(cur)
    m = re.match(r'    (\w+__\S+)\s+(?:\S+ )?\s*([\d.,]+)\s*$', l)
    if m: cur[m[1]] = float(m[2].replace(',', ''))
at, tu, b16 = E; al = {a: v for a, v in at.items() if a.startswith(P)}; V['at mem'] = n0(100 * at[P + 'long_scoreboard'] / sum(al.values())); V['at busy'] = n0(at['dram__throughput.avg.pct_of_peak_sustained_elapsed']); V['at warps'] = n0(at['sm__warps_active.avg.per_cycle_active'])
assert at[P + 'barrier'] == 0 and at['smsp__thread_inst_executed_per_inst_executed.ratio'] == 32 and b16['smsp__thread_inst_executed_per_inst_executed.ratio'] == 16 and .26e9 < at['dram__bytes_op_read.sum'] < .28e9
pc = [int(x.replace(',', '')) for x in re.findall(r'(?m)^    l1tex\S+ .*?([\d,]+)$', read('out/pieces.txt'))]; V['pA'], V['pAc'] = n0(pc[1] / pc[0]), n0(pc[3] / pc[2]); assert pc[:4] == [2097152, 67108864, 2097152, 8388608]
V['line rows'] = '\n'.join(f'<tr{" class=on" if k == 35 else ""}><td class="n">{k}</td><td><code>{html.escape(th.split(chr(10))[k - 1].strip())}</code></td><td class="n">{n0(cnt[k])}</td></tr>' for k in (33, 34, 35, 37))
lo = table('loops'); sm = lo['sort',]; V['sort s'] = f'{sm / 1000:.1f}'; V['sort ms'] = f'{(t["C"] - t["Cc"]) / 1000:.1f}'; V['sort n'] = f'{round(sm * 1000 / (t["C"] - t["Cc"]) / 100) * 100:,}'
V['lg1'], V['lf1'], V['lf4'] = (n0(lo[k,]) for k in ('1024 given', '1024 fixed', '4096 fixed')); assert lo['4096 given',] == S[4096][1] and abs(lo['4096 fixed',] / bill(4096)[2] - 1) < .0105
ck = {}
for s in starts('clock'):
    for l in s: q = re.match(r'(.+?) \| (\d+) MHz, ([\d.]+) W', l); ck.setdefault(q[1], []).append((int(q[2]), float(q[3])))
c1 = mid([x[0] for x in ck['1024 given']]); assert all(x[1] > 599 for x in ck['1024 given']) and all(x[1] < 590 for x in ck['4096 given']); V['lc1'], V['lb1'] = n0(c1), n0(bill(1024)[2] * 2895 / c1)
li = [int(x.replace(',', '')) for x in re.findall(r'smsp__inst_executed\.sum\s+inst\s+([\d,]+)', read('out/loopcount.txt'))]; assert len(li) == 4; per = [x / (N // 32) / k for x, k in zip(li, (1024, 1024, 4096, 4096))]; V['ipg'], V['ipf'] = f'{per[2]:.2f}', f'{per[3]:.2f}'
# ---- the full report: sections, tables, advice
REP, k = [], None
for l in read('out/report.txt').split('\n'):
    if re.match(r'  [abc]_\w+\(', l): k = []; REP.append(k); continue
    if k is None: continue
    m = re.match(r'    Section: (.+)', l)
    if m: k.append({'n': m[1].strip(), 'r': [], 'a': []}); hdr = 0; continue
    if re.match(r'    -+ ', l) or not l.strip() or not k: continue
    m = re.match(r'    (INF|OPT|WRN|ERR)\s+(.*)', l)
    if m: k[-1]['a'].append([m[1], m[2].strip()]); continue
    if l.startswith('          ') and k[-1]['a']: k[-1]['a'][-1][1] += ' ' + l.strip(); continue
    m = re.match(r'    (\S.*?) {2,}(?:(\S+) +)?(\S+)$', l)
    if m and m[1] != 'Metric Name': k[-1]['r'].append([m[1], m[2] or '', m[3]])
assert len(REP) == 6 and all(len(r) >= 7 for r in REP), [len(r) for r in REP]
adv = lambda i, s: next(a[1] for q in REP[i] for a in q['a'] if s in a[1]); est = lambda i, s: re.search(r'Speedup: ([\d.]+)%', adv(i, s))[1]
V['est B'] = est(2, 'sibling warps at a CTA barrier'); V['est C'] = est(4, 'threads being active per cycle')
for q, k in (('B', 'B'), ('C', 'C')): V['got ' + q] = f'{100 * (1 - t[k + "c"] / t[k]):.0f}'
assert 'All compute pipelines are under-utilized. Either this workload is very small or it doesn\'t issue enough warps per scheduler.' in adv(0, 'under-utilized')
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read()
        for tag, d, e in (('OUT', OUT, 1), ('FILE', F, 1), ('V', V, 0)): x = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if e else d[m[1]], x)
        sys.stdout.write(x)
else:
    top = lambda k: [[r, round(share(k, r), 1)] for r in sorted(R[k], key=lambda r: -R[k][r])[:6]]
    data = dict(t=t, lim=LIM, bytes={k: C[k]['dram__bytes_op_read.sum'] / 1e9 for k in C}, bar={k: share(k, 'barrier') for k in C}, mem={k: share(k, 'long_scoreboard') for k in C}, own={k: share(k, 'wait') for k in C}, next={k: share(k, 'no_instructions') for k in C}, now={k: share(k, 'selected') for k in C}, atomics=[float(V['at us'].replace(',', '')), int(V['at mem']), int(V['at busy']), int(V['at warps'])], lanes={k: C[k]['smsp__thread_inst_executed_per_inst_executed.ratio'] for k in C},
                warps={k: C[k]['sm__warps_active.avg.per_cycle_active'] for k in C}, busy={k: C[k]['dram__throughput.avg.pct_of_peak_sustained_elapsed'] for k in C}, steps=[[k, *v, bill(k)[2]] for k, v in S.items()], trace=TR, rep=REP)
    open(H + '/../parts/50_js_wk_data.js', 'w').write('// written by src/lesson10/fill.py from the recorded runs; do not edit by hand\nwindow.WKD=' + json.dumps(data, separators=(',', ':')) + ';\n')
    if '-v' in os.environ.get('WK', ''): print({k: v for k, v in V.items() if len(v) < 40}); print(OUT)
