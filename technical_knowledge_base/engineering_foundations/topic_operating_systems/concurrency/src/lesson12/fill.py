"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_sl_data.js. With files: prints them with @@V name@@ (a value, an output or table rows) and @@FILE name@@ (a program of this folder; name:first text to last text cuts a piece) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); sys.dont_write_bytecode = True
N = lambda n: [int(x.replace(',', '')) for x in R(n).split('\n')]; c = lambda x: f'{x:,}'
count, one, ln, lock, race, lr, half = (N(n) for n in ('count', 'count_one', 'count_len', 'count_lock', 'race', 'lock_race', 'half'))
assert all(set(N(n)) == {2000000} for n in ('count_one', 'count_len', 'count_lock', 'count_own', 'mutex', 'atomic', 'lock_spin', 'lock_futex'))
rare = [(int(a), int(b)) for a, b in re.findall(r'(\d+) additions each: +(\d+) of 3000', R('rare'))]; assert len(rare) == 6
pct = lambda b: '0' if not b else f'{100 * b / 3000:.1f}%'
oc = R('onecpu').split('- 1,000 million each, one CPU\n'); assert set(re.findall(r'^\d+$', oc[0], re.M)) == {'2000000'}; oc = [int(x) for x in oc[1].split()]
T = {}
for m in re.finditer(r'threads (\d), ([^:]+): sleeps (\d+) .*?time ([\d.]+) ms.*?kernel ([\d.]+) ms', R('times')): T.setdefault((int(m[1]), m[2]), []).append((float(m[3]), float(m[4]), float(m[5])))
T = {k: tuple(st.median(x) for x in zip(*v)) for k, v in T.items() if len(v) == 3}; assert len(T) == 5
keys = [(1, 'no lock'), (1, 'a lock for each addition'), (2, 'a lock for each addition'), (4, 'a lock for each addition'), (2, 'own sum, one lock each')]; P = [T[k] for k in keys]
ms = lambda x: f'{x:.1f}' if x < 20 else f'{x:.0f}'
hold = re.findall(r'waited ([\d.]+) s and used ([\d.]+) s', R('hold')); assert len(hold) == 2
# strace: process numbers become names, the address of the lock becomes "lock"; the lines about the end of threads (pthread_join) are left out
tr = R('holdtrace').split('\n'); w = next(l for l in tr if 'FUTEX_WAIT_PRIVATE' in l); two = re.search(r'pid +(\d+)', w)[1]; adr = re.search(r'futex\((0x\w+)', w)[1]
i = tr.index(w); wake = next(l for l in tr[i:] if 'FUTEX_WAKE_PRIVATE, 1) = 1' in l); onep = re.search(r'pid +(\d+)', wake)[1]; back = next(l for l in tr[i:] if f'[pid {two}]' in l and 'resumed' in l); last = next(l for l in tr[i:] if f'[pid {two}]' in l and 'FUTEX_WAKE_PRIVATE, 1) = 0' in l)
trace = '\n'.join(re.sub(r' +\)', ' )', x).replace(f'[pid {onep}]', '[thread 1]').replace(f'[pid {two}]', '[thread 2]').replace(adr, 'lock') for x in (w, wake, back, last)); trace = re.sub(r'resumed> ?\) +=', 'resumed>) =', trace)
fc = re.findall(r'(\w+): (\d+) waits, (\d+) wakes', R('futexcount')); assert all(a == b == '0' for n, a, b in fc if n == 'one'); fm = [(int(a), int(b)) for n, a, b in fc if n == 'mutex']
ts = [l for l in R('tsan').split('\n') if l.strip()]; k = next(i for i, l in enumerate(ts) if 'WARNING' in l); ts = [re.sub(r' \((pid=\.\.\.|race100\+\w+)\)', '', l) for l in ts[k:k + 5]]; ts = [re.sub(r' at 0x\w+', '', l) for l in ts]; assert '\n200\n' in R('tsan')
order = [int(x) for x in re.findall(r'plain: both read 0 in (\d+)', R('order'))]; assert len(re.findall(r'(?:SC|LOCK): both read 0 in 0 of', R('order'))) == 6
def cpus(n):
    d = {}
    for m in re.finditer(r'^(.+?) +(\d) thread\(s\): ([\d.]+) s on the clock, ([\d.]+) s', R(n), re.M): d.setdefault((m[1], int(m[2])), []).append(float(m[3]))
    return {k: st.median(v) for k, v in d.items() if len(v) == 3}
G, F = cpus('cpus'), cpus('cpus_free')
W = [('a Python loop', 'a Python loop', G), ('NumPy sorting', 'NumPy sorting', G), ('hashing 200 MB', 'hashing (hashlib)', G), ('sleeping 1 s', 'sleeping', G), ('a Python loop', 'a Python loop, Python without the GIL (3.14)', F)]
gil = [(s, d[(k, 1)], d[(k, 2)]) for k, s, d in W]
fr = {}
for m in re.finditer(r'^3\.(10|14)(?: GIL=(\d))? (\w+) ([\d,]+)$', R('free'), re.M): fr.setdefault((m[1] + ('' if m[2] != '0' else 'free'), m[3]), []).append(int(m[4].replace(',', '')))
fr.update({('13', n): N(n) for n in ('count_one', 'count_len', 'count', 'count_lock')})
def cell(v): return '2,000,000' if set(v) == {2000000} else f'<b>{min(v) / 1e6:.2f} to {max(v) / 1e6:.2f} million</b>'
vers = ['10', '13', '14', '14free']; LINES = [('count_one', 'steps += 1'), ('count_len', 'steps += len(line)'), ('count', 'steps += int(line)'), ('count_lock', 'with lock: steps += int(line)')]
frows = '\n'.join(f'<tr><td><code>{s}</code></td>' + ''.join(f'<td class="n">{cell(fr[(v, n)])}</td>' for v in vers) + '</tr>' for n, s in LINES)
lines = lambda x, f=c: '\n'.join(f(v) for v in x); mil = lambda v: f'{v / 1e6:.2f}'
V = {'count': lines(count), 'one': lines(one), 'locked': lines(lock), 'race': lines(race, str), 'lock race': lines(lr, str), 'half': lines(half), 'count lo': mil(min(count)), 'count hi': mil(max(count)), 'race lo': c(min(race)), 'half lo': mil(min(half)), 'half hi': mil(max(half)), 'lr lo': mil(min(lr)), 'lr hi': mil(max(lr)),
     'shared': R('shared'), 'spin5': lines(N('lock_spin'), str), 'rare rows': '\n'.join(f'<tr><td class="n">{c(a)}</td><td class="n">{c(b)}</td><td class="n">{pct(b)}</td></tr>' for a, b in rare), 'rare 100': str(rare[1][1]),
     'one cpu wrong': str(sum(x != 2000000000 for x in oc)), 'one cpu lost': f'{(2000000000 - min(oc)) / 1e6:.0f}',
     **{f't{i}': ms(p[1]) for i, p in enumerate(P)}, **{f's{i}': c(int(p[0])) for i, p in enumerate(P)}, 'ns': f'{P[1][1] * 1e6 / 2e6:.1f}', 'k2': f'{P[2][2]:.0f}', 't3 s': f'{round(P[3][0], -3):,.0f}',
     'spin wait': hold[0][0], 'spin cpu': f'{float(hold[0][1]):.2f}', 'sleep wait': hold[1][0], 'sleep cpu': f'{float(hold[1][1]):.2f}', 'trace': html.escape(trace, quote=False), 'waits': f'{min(a for a, _ in fm)} to {max(a for a, _ in fm)}', 'wakes': f'{min(b for _, b in fm)} to {max(b for _, b in fm)}',
     'tsan': html.escape('\n'.join(ts), quote=False), 'order lo': c(min(order)), 'order hi': c(max(order)), 'gil rows': '\n'.join(f'<tr><td>{s}</td><td class="n">{a:.2f} s</td><td class="n">{b:.2f} s</td><td>{"in turns" if b > 1.6 * a else "at the same time"}</td></tr>' for s, a, b in gil), 'free rows': frows,
     'loop1': f'{gil[0][1]:.2f}', 'loop2': f'{gil[0][2]:.2f}', 'dis one': '\n'.join(R('dis').split('\n-')[0].split('\n')[7:11]), 'dis int': '\n'.join(R('dis').split('\n-\n')[1].split('\n')[7:13])}
sr = [int(x) for x in re.findall(r'(\d+) of 300 starts wrong', R('starts'))]; assert len(sr) == 3; V['starts'] = f'{min(sr)}, {sorted(sr)[1]} and {max(sr)}'; V['busy'] = re.search(r'(\d+) of 300 starts wrong', R('starts_busy'))[1]
fx = {}
for m in re.finditer(r'threads (\d), steps 2000000: calls \d+, waits that slept (\d+), waits refused (\d+), wakes that woke (\d+), wakes for nobody (\d+)', R('futex')): assert m[2] == m[4]; fx.setdefault(int(m[1]), []).append([int(m[i]) for i in (2, 3, 5)])
assert {k: len(v) for k, v in fx.items()} == {1: 7, 2: 7, 4: 7}; r0 = lambda x: c(round(x, -3 if x > 9999 else -2 if x > 999 else 0)); rg = lambda v: '0' if not any(v) else f'{r0(min(v))} to {r0(max(v))}'
# ranges over our 7 starts for each column and the expert's reruns (28 more with two threads, 7 with four: README), rounded outwards
RG = [('0', '15 to 65', '3,000 to 30,000'), ('0', '50,000 to 200,000', '180,000 to 270,000'), ('0', '220,000 to 440,000', '470,000 to 600,000')]
for i in range(3):
    for j, k in enumerate((1, 2, 4)):
        lo, hi = ([int(x.replace(',', '')) for x in RG[i][j].split(' to ')] * 2)[:2]; assert all(lo <= x[i] <= hi for x in fx[k]), (i, k, fx[k])
V['futex rows'] = '\n'.join(f'<tr><td>{n}</td>' + ''.join(f'<td class="n">{t}</td>' for t in RG[i]) + '</tr>' for i, n in enumerate(['waits that slept, each woken later', 'waits refused: the number had changed', 'wakes for nobody']))
pf = sorted(int(x) for x in re.findall(r'(\d+) +syscalls:sys_enter_futex', R('futex_guest').split('- one thread')[0])); assert len(pf) == 3; V['perf'] = f'{c(pf[0])}, {c(pf[1])} and {c(pf[2])}'
def piece(a):
    n, _, cut = a.partition(':'); s = open(f'{H}/{n}').read().rstrip()
    if cut: x, y = cut.split(' to '); i = s.index(x); s = s[i:s.index(y, i) + len(y)]
    return html.escape(s, quote=False)
if len(sys.argv) > 1:
    for f in sys.argv[1:]: t = open(f).read(); t = re.sub(r'@@FILE ([^@]+)@@', lambda m: piece(m[1]), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    d = dict(count=count, one=one, race=race, rare=rare, times=[(k[0], k[1], int(p[0]), p[1]) for k, p in zip(keys, P)], gil=gil)
    open(H + '/../parts/40_js_sl_data.js', 'w').write('// written by src/lesson12/fill.py from the recorded runs; do not edit by hand\nwindow.SLD=' + json.dumps(d, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print(json.dumps(V, indent=1))
