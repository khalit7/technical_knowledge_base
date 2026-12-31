"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_vg_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (a value, table rows or a cut of a program) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as S, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); F = lambda n: open(f'{H}/{n}').read().rstrip()
see = {k: R('see_' + k).split('\n') for k in ('pc', 'container', 'guest')}; kern = {k: next(l for l in v if re.match(r'\d+\.\d+\.\d+', l)) for k, v in see.items()}
assert R('uname_container') == kern['container'] == kern['pc'] != kern['guest'] and see['container'] == see['pc']
# times: the middle of three starts
def times(name, key): return [float(re.search(key + r' ([\d.]+)', R(f'{name}{i}'))[1]) for i in (1, 2, 3)]
mid = lambda x: S.median(x); T = {(w, k): times('cost_' + w, k) for w in ('pc', 'guest') for k in ('addition', 'getppid', 'cpuid')}; port = times('cost_guest', 'port')
for k in ('getppid', 'cpuid'): assert all((max(v) - min(v)) / mid(v) < .05 for v in (T['pc', k], T['guest', k])), k
f0 = lambda x: f'{x:,.0f}'; ex = mid(T['guest', 'cpuid']) - mid(T['pc', 'cpuid']); exus = f'{ex / 1000:.1f}'
far = open(H + '/../raw/far_boots.txt').read(); FAR = {(w, k): [float(x) for x in re.findall(r'^' + w + r' \d .*?' + k + r' pages ([\d.]+)', far, re.M)] for w in ('pc', 'guest') for k in ('small', 'huge')}
assert all(len(v) == 18 for v in FAR.values()); slower = sum(a > b for a in FAR['guest', 'small'] for b in FAR['pc', 'small'])
# counts: first of the two starts, first time of each piece of work
C, Q, Y = {}, {}, {}
for l in R('count1').split('\n'):
    m = re.match(r'(\w+) +(\d+) exits +(\d+) +to QEMU +(\d+)', l)
    if m and m[1] not in C: last = m[1]; C[last], Q[last] = int(m[3]), int(m[4])
    elif 'why:' in l and last not in Y: Y[last] = eval(l.split('why:')[1].split(' qemu:')[0])
assert Y['cpuid']['114'] == 10000; base = C['nothing']; per = lambda k, n: (C[k] - base) / n
q = R('count1'); vm = {k: int(re.search(k + r':\\t +(\d+)', q)[1]) for k in ('VmSize', 'VmRSS')}; names = [x.strip() for x in re.search(r'threads: \|(.*)', q)[1].split('|')]
rounds, cur = [], None
for l in R('steal').split('\n'):
    if l in ('alone', 'together'): cur = l; continue
    m = re.match(r'machine (\w): .* clock ([\d.]+) cpu ([\d.]+); .* user (\d+) .* steal (\d+)', l); rounds.append((cur, m[1], float(m[2]), int(m[4]) / 100, int(m[5]) / 100, float(m[3])))
rounds = [rounds[i:i + 3] for i in (0, 3, 6)]; rows = ''.join('<tr%s><td>%s</td><td class="n">%.1f</td><td class="n">%.1f</td><td class="n">%s</td></tr>\n' % (' class=on' if c == 'together' else '', f'round {i + 1}, ' + ('A alone' if c == 'alone' else f'{n} beside {"B" if n == "A" else "A"}'), a, u, f'{s:.2f}' if s < 1 else f'{s:.1f}') for i, r in enumerate(rounds) for c, n, a, u, s, _ in [r[0]] + sorted(r[1:], key=lambda x: x[1]))
al = [r[0] for r in rounds]; to = [x for r in rounds for x in r[1:]]
start = {k: [float(re.search(k + r': ([\d.]+) ms', R(f'start{i}'))[1]) for i in (1, 2, 3)] for k in ('process', 'container')}; boot = [float(R(f'boot{i}').split('\n')[1].split()[0]) for i in (1, 2, 3)]
prog = F('tiny_vm.py'); loop = prog[prog.index('while True:'):prog.index('    else:\n')].rstrip(); esc = lambda s: html.escape(s, quote=False)
crash = [l for l in R('crash').split('\n') if not re.search(r'guest \| \[ .*\](?!.*Kernel panic)', l)]; crash = [re.sub(r', exit code \d+$|\[ +[\d.]+\] ', '', l) for l in crash if 'GUEST kernel' not in l and 'kernel of the PC' not in l]
V = {'bytes': str(len(bytes.fromhex(re.search(r'fromhex\("""(.*?)"""', prog, re.S)[1]))), 'k pc': kern['pc'], 'k container': kern['container'], 'k guest': kern['guest'], 'kp': re.match(r'\d+\.\d+', kern['pc'])[0], 'kg': re.match(r'\d+\.\d+', kern['guest'])[0], 'rss MB': f0(vm['VmRSS'] * 1024 / 1e6),
  'add pc': f"{mid(T['pc', 'addition']):.1f}", 'add guest': f"{mid(T['guest', 'addition']):.1f}", 'call pc': f0(mid(T['pc', 'getppid'])), 'call guest': f0(mid(T['guest', 'getppid'])), 'cpuid pc': f0(mid(T['pc', 'cpuid'])), 'cpuid guest': f0(mid(T['guest', 'cpuid'])),
  'exit us': exus, 'exit calls': f0(mid(T['guest', 'cpuid']) / mid(T['guest', 'getppid'])), 'port us': f'{mid(port) / 1000:.1f}', 'cost spread': '5%', 'share ms': exus, 'share pc': f'{ex * 1000 / 1e9 * 100:.2f}',
  'st alone': f'{mid([x[2] for x in al]):.1f}', 'st stolen': f'{mid([x[4] for x in to]):.1f}', 'st cpu': f'{mid([x[5] for x in to]):.1f}', 'steal rows': rows, 'start c': f0(mid(start['container'])), 'start p': f"{mid(start['process']):.1f}", 'boot': f'{mid(boot):.1f}',
  'groups': re.search(r'groups: (\d+)', R('iommu'))[1], 'detect pc': R('detect_pc'), 'detect guest': R('detect_guest').split('\n')[1], 'vendor': see['guest'][-1], 'loop': esc(loop), 'd add': C['add'] - base, 'd chars': Q['add'] - Q['nothing'], 'd rest': C['add'] - base - Q['add'] + Q['nothing'], 'n nested': Y['touch']['1024'], 'per ide': f0(per('ide', 1000)), 'per virtio': f"{per('virtio', 1000):.0f}",
  **{'n ' + k: f'{C[k]:,}' for k in C}, 'q ide': f"{Q['ide']:,}", 'q virtio': str(Q['virtio'])}
for (w, k), v in FAR.items(): V[f'far {w} {k}'] = f'{mid(v):.1f}'
for (w, k), v in FAR.items(): V[f'far r {w} {k}'] = f'{min(v):.1f} to {max(v):.1f}'
V['far pairs'] = f'{slower} of {18 * 18}'; clock = lambda k: float(re.search(r'^' + k + r' .*clock ([\d.]+)', R('count1'), re.M)[1]); V['s ide'], V['s virtio'] = f"{clock('ide'):.2f}", f"{clock('virtio'):.2f}"
V['d touch'] = C['touch'] - base; V['d touch chars'] = Q['touch'] - Q['nothing']; V['d touch rest'] = V['d touch'] - V['d touch chars'] - V['n nested']; V['kinds'] = R('iommu_type').strip('\n')
assert sum(int(l.split()[0]) for l in R('iommu_type').split('\n')) == int(V['groups'])
V['far say'] = open(H + '/far_say.html').read().rstrip()
OUT = {'crash': '\n'.join(crash), 'qemu': 'threads: ' + ', '.join(n for n in names if n) + '\n' + '\n'.join(f'{k}:  {v} kB' for k, v in vm.items()), 'tiny': R('tiny'), 'virtio': '\n'.join(l.split()[1] for l in R('virtio').split('\n'))}
FILES = {n: F(n) for n in os.listdir(H) if n.endswith(('.py', '.sh', '.c'))}
if len(sys.argv) > 1:
    for p in sys.argv[1:]:
        s = open(p).read()
        for tag, d, e in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('V', V, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda q: esc(d[q[1]]) if e else str(d[q[1]]), s)
        sys.stdout.write(s)
else:
    bars = [['an addition', per('add', 1e8)], ['a system call', per('call', 1e5)], ['a new page', per('touch', 1e4)], ['a cpuid', per('cpuid', 1e4)], ['a sleep', per('sleep', 100)]]
    open(H + '/../parts/40_js_vg_data.js', 'w').write('// written by src/lesson19/fill.py from the recorded runs; do not edit by hand\nwindow.VGD=' + json.dumps(dict(bars=bars, ide=round(per('ide', 1000)), virtio=round(per('virtio', 1000)), steal=[[x[1], x[2], x[3], x[4]] for x in [rounds[0][0]] + sorted(rounds[0][1:], key=lambda x: x[1])], kp=V['kp'], kg=V['kg']), separators=(',', ':')) + ';\n')
    if 'show' in os.environ: [print(k, '=', v) for k, v in V.items()]; [print('--', a, c, sep='\n') for a, c in OUT.items()]; print({k: v for k, v in T.items()}, FAR, start, boot, port)
