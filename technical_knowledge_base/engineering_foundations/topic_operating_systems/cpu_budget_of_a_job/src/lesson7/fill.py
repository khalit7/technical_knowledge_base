"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_cb_data.js. With files: prints them with @@V name@@ (a value or table rows) and @@FILE name@@ (a program of this folder) filled in. show=1 lists the values."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); med = st.median; V = {}
mid = lambda L, k: sorted(L, key=k)[len(L) // 2]; td = lambda *a: ''.join(f'<td class="n">{x}</td>' for x in a); ROW = lambda cells, on=0: f'<tr{" class=" + chr(34) + "on" + chr(34) if on else ""}>{cells}</tr>'
stat = lambda x: {k: int(v) for k, v in re.findall(r'^(\w+) (\d+)$', x, flags=re.M)}
# the puzzle: the start whose run with 16 threads is the middle one
W = [re.split(r'^(?=\d+ threads)', x, flags=re.M)[1:] for x in re.split(r'^- .*\n', R('wide'), flags=re.M) if x.strip()]; assert len(W) == 3
num = lambda x: tuple(map(float, re.search(r'in ([\d.]+) s, ([\d.]+) s', x).groups())); a, b = mid(W, lambda w: num(w[0])); (c16, u16), (c2, u2) = num(a), num(b); s16, s2 = stat(a), stat(b)
V |= {'wide 16': a.split('\n')[0], 'wide 2': b.split('\n')[0], 'wide 16 clock': c16, 'wide 16 cpu': u16, 'wide 2 clock': c2, 'wide 2 cpu': u2, 'wide factor': f'{c16 / c2:.1f}', 'wide extra': round(u16 - u2), 'burn 16': round(u16 * 10), 'burn 2': round(u2 * 10),
      'stat 16': '\n'.join(l for l in a.split('\n') if re.match(r'(usage_usec|nr_periods|nr_throttled|throttled_usec) ', l)), 'stat usage': f'{s16["usage_usec"] / 1e6:.1f}', 'stat thr': s16['nr_throttled'], 'stat per': s16['nr_periods'], 'stat tusec': round(s16['throttled_usec'] / 1e6), 'stat2 thr': s2['nr_throttled'], 'stat2 per': s2['nr_periods']}
V |= {'stat each': f'{s16["throttled_usec"] / 1e6 / s16["nr_throttled"]:.2f}', 'stat cpus': round(s16['throttled_usec'] / 1e3 / s16['nr_throttled'] / 87.5)}
# who sees what
S = [dict(re.findall(r'(os\.\w+|affinity|nproc|numpy|torch|torch-inter) (\d+)', l.split('cpu.max')[0])) for l in R('seen').split('\n') if l.startswith('os.')]
V['seen rows'] = '\n'.join(ROW(f'<td>{n}</td>' + td(s['os.cpu_count'], s['os.process_cpu_count'], s['numpy'], s['torch'], w)) for n, s, w in zip(('on the PC, no container', 'container, <code>--cpus 2</code>', 'container, <code>--cpus 2 --cpuset-cpus 20,21</code>'), S, (32, 2, 2)))
V['budget'] = R('budget')
# requests
Q = [(l.split()[0], list(map(int, l.split(':')[1].split()))) for l in R('request').split('\n') if 'ms per request' in l]; req = mid([q for n, q in Q[:3]], lambda q: sum(q)); assert [n for n, _ in Q] == ['8', '8', '8', '4', '8']
V |= {'req min': min(req), 'req max': max(req), 'req slow': sum(x > 45 for x in req), 'req8 min': min(Q[4][1]), 'req8 max': max(Q[4][1])}
# the sweeps
P = r'threads (\d+) waiting (\w+): \d+ steps in ([\d.]+) s, ([\d.]+) steps/s, CPU ([\d.]+) s, stopped (\d+) of (\d+), step middle ([\d.]+) ms, slowest (\d+) ms'
def sweep(t): o = {}; [o.setdefault((int(m[0]), m[1]), []).append(tuple(map(float, m[2:]))) for m in re.findall(P, t)]; return {k: mid(v, lambda r: r[1]) for k, v in o.items()}
B = sweep(R('sweep')); T = (1, 2, 3, 4, 8, 16); sw = [(t, *B[t, 'default']) for t in T]
m16 = sorted(float(m[7]) for m in re.findall(P, R('sweep')) if m[:2] == ('16', 'default')); f8 = B[8, 'default']; V |= {'sw16 mids': ', '.join(f'{x:.0f}' for x in m16[:-1]) + f' and {m16[-1]:.0f}', 'sw8 cpu': f'{f8[2]:.1f}', 'sw8 per': round(f8[2] * 10), 'sw8 fit': round(200 / round(f8[2] * 10))}
V['sweep rows'] = '\n'.join(ROW(td(t, round(r), f'{c:.1f} s', f'{int(s)} of {int(p)}', f'{m:.0f} ms' if t < 16 else f'{m16[0]:.0f} to {m16[-1]:.0f} ms, not stable', f'{int(x)} ms'), t == 2) for t, k, r, c, s, p, m, x in sw)
V |= {'sw8 mid': f'{B[8, "default"][5]:.0f}', 'sw8 rate': round(B[8, 'default'][1]), 'sw2 rate': round(B[2, 'default'][1]), 'sw8 max': int(B[8, 'default'][6])}
V['passive rows'] = '\n'.join(ROW(f'<td>{n}</td>' + td(f'{B[16, k][0]:.1f} s', f'{B[16, k][2]:.1f} s')) for n, k in (('as usual', 'default'), ('<code>OMP_WAIT_POLICY=passive</code>', 'passive'))) + '\n' + ROW('<td>for comparison: 2 threads, as usual</td>' + td(f'{B[2, "default"][0]:.1f} s', f'{B[2, "default"][2]:.1f} s'))
X = re.split(r'^- start \d, limit (\d)\n', R('sweep4'), flags=re.M)[1:]; L4 = sweep('\n'.join(x for n, x in zip(X[::2], X[1::2]) if n == '4')); L8 = sweep('\n'.join(x for n, x in zip(X[::2], X[1::2]) if n == '8'))
V |= {'lim8 2': round(L8[2, 'default'][1]), 'lim8 8': round(L8[8, 'default'][1]), 'lim4 best': max(L4, key=lambda k: L4[k][1])[0], 'lim4 list': ', '.join(f'{k[0]} threads: {round(r[1])}' for k, r in sorted(L4.items())) + ' steps per second'}
X = re.split(r'^- start \d, limit (\d)\n', R('passive'), flags=re.M)[1:]; P4, P8 = (sweep('\n'.join(x for n, x in zip(X[::2], X[1::2]) if n == q)) for q in '48')
V |= {'pas4 2': f'{P4[2, "passive"][2]:.1f}', 'pas4 3': f'{P4[3, "passive"][2]:.1f}', 'l4 2': f'{P4[2, "default"][2]:.1f}', 'l4 3': f'{P4[3, "default"][2]:.1f}'}
r8 = [float(m[3]) for n, x in zip(X[::2], X[1::2]) if n == '8' for m in re.findall(P, x)]; r8 = sorted(100 * (1 - p / d) for d, p in zip(r8[::2], r8[1::2])); assert len(r8) == 3; V['pas8 less'] = f'{r8[0]:.0f} to {r8[-1]:.0f}%'
# threads multiply
M = [(x[1].strip(), stat(x[2]), x[0].strip()) for x in re.findall(r'^set: ?(.*)\n(trainer.*)\n((?:\w+ \d+\n?)+)', R('many'), flags=re.M)]; assert len(M) == 15; SET = lambda e: [m for m in M if m[2] == e]; use = lambda m: m[1]['usage_usec'] / 1e6; ONE, OB, OP = '--env=OMP_NUM_THREADS=1', '--env=OPENBLAS_THREAD_TIMEOUT=4', '--env=OMP_WAIT_POLICY=passive'; d0, d1 = mid(SET(''), use), mid(SET(ONE), use)
cnt = lambda m: list(map(int, re.findall(r'\d+', m[0]))); n0, n1 = cnt(d0), cnt(d1); assert all(cnt(m) == (n1 if m[2] == ONE else n0) for m in M)
V['pool rows'] = '\n'.join(ROW(f'<td>{n}</td>' + td(f'{min(map(use, SET(e))):.0f} to {max(map(use, SET(e))):.0f} s')) for e, n in (('', 'as usual'), (OB, 'OpenBLAS sleeps early (<code>OPENBLAS_THREAD_TIMEOUT=4</code>)'), (OP, 'OpenMP sleeps at once (<code>OMP_WAIT_POLICY=passive</code>)'), (OP + ' ' + OB, 'both')))
bt = [int(x) + 1 for x in re.findall(r'worker \d: .*over 0.3 s: (\d+)', R('busy_threads'))]; assert max(bt) - min(bt) <= 1; V['bt busy'] = round(med(bt))
V |= {'many def': d0[0], 'many one': d1[0], 'many trainer': n0[0], 'many worker': n0[1], 'many total': sum(n0), 'many total1': sum(n1), 'many cpu': round(d0[1]['usage_usec'] / 1e6), 'many cpu1': f'{d1[1]["usage_usec"] / 1e6:.1f}', 'many clock': f'about {round(d0[1]["nr_periods"] / 10)}', 'many clock1': f'about {d1[1]["nr_periods"] / 10:.1f}'}
# the loader
P = r'workers (\d+): ([\d.]+) ms per step; trainer on a CPU (\d+)%, in the queue (\d+)%, asleep -?(\d+)%; a worker on a CPU (\d+)%, in the queue (\d+)%; CPU (\d+) ms per step; stopped (\d+) of (\d+)'
X = re.split(r'^- start \d, limit (\d)\n', R('loader'), flags=re.M)[1:]; LD = {}
for n, x in zip(X[::2], X[1::2]):
    for m in re.findall(P, x): LD.setdefault((int(n), int(m[0])), []).append(tuple(map(float, m[1:])))
LD = {k: mid(v, lambda r: r[0]) for k, v in LD.items()}; w = (0, 1, 2, 3, 4, 6); hand = lambda n: 84 if n == 0 else max(20, 64 / n); pc = lambda r: [f'{int(x)}%' for x in r[1:4]]
V['load8 rows'] = '\n'.join(ROW(td(n, f'{LD[8, n][0]:.0f} ms', f'{hand(n):.0f} ms', *pc(LD[8, n])), n == 4) for n in w)
V['load2 rows'] = '\n'.join(ROW(td(n, f'{LD[2, n][0]:.0f} ms', *pc(LD[2, n]), f'{int(LD[2, n][7])} of {int(LD[2, n][8])}'), n == 2) for n in w)
sl = sorted(int(m[4]) for n, x in zip(X[::2], X[1::2]) if n == '2' for m in re.findall(P, x) if m[0] == '6'); V['l2 sleep'] = f'{sl[0]} to {sl[-1]}%'
E = {k: sorted(map(float, re.findall(rf'^{k}: ([\d.]+)', R('evaluator'), flags=re.M))) for k in ('alone', 'with an evaluator', 'evaluator at nice 10')}; V |= {'ev alone': round(E['alone'][1]), 'ev with': round(E['with an evaluator'][1]), 'ev nice': round(E['evaluator at nice 10'][1]), 'ev cpus': f'{med(map(float, re.findall(r"with an evaluator:.*evaluator ([\d.]+) CPUs", R("evaluator")))):.2f}'}
# limit and share, virtual machine: the middle round
G = {}; [G.setdefault((s, how), []).append((int(j), int(o))) for s, how, j, o in re.findall(r'^(.+); (both|alone): job (\d+)%  other (\d+)%', R('share'), flags=re.M)]
NAME = {'weights 100 and 100': 'weight 100, the other 100', 'weights 300 and 100': 'weight 300, the other 100', 'limit 0.3 CPU': 'limit of 0.3 CPUs, equal weights'}; G = {k: mid(v, lambda r: r[0]) for k, v in G.items()}
V['share rows'] = '\n'.join(ROW(f'<td>{n}</td>' + td(f'{G[k, "both"][0]}%', f'{G[k, "both"][1]}%', f'{G[k, "alone"][0]}%')) for k, n in NAME.items())
# older runs for the Advanced tab
O = json.load(open(H + '/../advanced/old_runs.json')); f0 = lambda x: f'{x:,.0f}'
V['old cpus'] = '\n'.join(ROW(f'<td><code>{c["flags"]}</code></td>' + td(c['cpu_count'], c['affinity'], c['nproc'], c['torch'])) for c in O['cpus'])
V['old thr'] = '\n'.join(ROW(f'<td><code>{r["flags"]}</code>, {r["n"]} thread{"s" * (r["n"] > 1)}</td>' + td(f0(r['cpu_ms']), f'{max(0, r["period"] / 1000 - r["quota"] / 1000 / r["n"]):.0f}', f'{min(r["max_gap"]):.0f} to {max(r["max_gap"]):.0f}' if r['n'] > 1 else f'{r["max_gap"][0]:.0f}', f'{r["nr_throttled"]} of {r["nr_periods"]}', f0(r['throttled_ms']))) for r in O['throttle'])
def grid(q):
    c = lambda t, w: [g for g in O['grid'] if (g['q'], g['T'], g['W']) == (q, t, w)]; m = {(t, w): med(g['med'] for g in c(t, w)) for t in (1, 2, 4, 5) for w in (0, 1, 2, 4)}; b = min(m, key=m.get)
    return '\n'.join('<tr><td>%d thread%s</td>' % (t, 's' * (t > 1)) + ''.join(f'<td class="n"{" style=" + chr(34) + "background:var(--hl);font-weight:700" + chr(34) if (t, w) == b else ""}>{m[t, w]:.0f} ms <span class="mute">({100 * med(g["thr"] / g["per"] for g in c(t, w)):.0f}%)</span></td>' for w in (0, 1, 2, 4)) + '</tr>' for t in (1, 2, 4, 5))
for q in (1, 2, 4): V[f'old grid {q}'] = grid(q)
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('wide.py', 'budget.py', 'request.py', 'many.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@FILE ([^@]+)@@', lambda m: html.escape(FILES[m[1]], quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: str(V[m[1]]), t))
else:
    d = dict(hero=[[16, c16, u16], [2, c2, u2]], req=req, thr=[[16, s16['nr_periods'], s16['nr_throttled']], [2, s2['nr_periods'], s2['nr_throttled']]], many=[n0, n1], mid16=[m16[0], m16[-1]], sweep=[[t, r, m] for t, k, r, c, s, p, m, x in sw], load=[[q, [[n, LD[q, n][0], *LD[q, n][1:4]] for n in w]] for q in (8, 2)], share=[[NAME[k], how, *G[k, how]] for k in NAME for how in ('both', 'alone')])
    open(H + '/../parts/40_js_cb_data.js', 'w').write('// written by src/lesson7/fill.py from the recorded runs; do not edit by hand\nwindow.CBD=' + json.dumps(d, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: [print(k, '=', v) for k, v in V.items()]
