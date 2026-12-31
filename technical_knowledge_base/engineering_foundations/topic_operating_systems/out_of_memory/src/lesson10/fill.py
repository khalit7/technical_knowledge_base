"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_om_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); num = lambda n: f'{n:,}'
row = lambda cells, on=False: f'<tr{" class=on" if on else ""}>' + ''.join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(cells)) + '</tr>'
esc = lambda s: html.escape(s, quote=False)
mem = {k: dict(zip(('total', 'used', 'free', 'shared', 'cache', 'available'), map(int, re.search(r'Mem: +(.*)', R(k))[1].split()))) for k in ('free_start', 'free_read', 'free_taken')}
job = R('job').split('\n'); assert job[-2:] == ['524288000'] * 2 and job[-3] == 'exit code 137' and 'Killed' in job[-4]
spare = int(re.findall(r'has ([\d,]+) MB', R('job'))[-1].replace(',', ''))
who = [list(map(int, re.findall(r'(\d+) MB', l))) for l in R('who').split('\n')[1:6]]; assert [len(x) for x in who] == [3, 3, 3, 3, 1]
way = [[int(x) for x in re.findall(r'(?:own|files|shm|kernel) +(\d+)(?= |$)', l)] for l in R('way').split('\n')[:4]]; assert all(len(x) == 4 for x in way), way
P = lambda n: [[int(x.replace(',', '')) for x in m] for m in re.findall(r'pass \d: +([\d,]+) ms, +([\d,]+) major', R(n))]
pin = [int(x) for x in re.findall(r'pswpin (\d+)', R('swap_1000_2'))]; passes = lambda n: '\n'.join(l for l in R(n).split('\n') if l.startswith('pass'))
def table(k): return {n: (int(rss), int(pt) // 4096, int(adj)) for rss, pt, adj, n in re.findall(r'\[ +\d+\] +\d+ +\d+ +\d+ +(\d+) +\d+ +\d+ +\d+ +(\d+) +\d+ +(-?\d+) (\w+)', R('kill_' + k))}
K0, K5 = table('0'), table('500'); unit = int(re.search(r'Mem: +(\d+)', R('kill_0'))[1]) * 1_000_000 // 4096 // 1000; assert unit == 247 and list(K0) == ['trainer', 'worker', 'notebook'] and K5['worker'][2] == 500
K5 = dict(K0, worker=K0['worker'][:2] + (500,)); pts = lambda t: {n: a + b + c * unit for n, (a, b, c) in t.items()}; S0, S5 = pts(K0), pts(K5)
assert max(S0, key=S0.get) == 'trainer' and '(trainer)' in R('kill_0') and max(S5, key=S5.get) == 'worker' and '(worker) total-vm' in R('kill_500')
leak = {k: [int(x) for x in re.findall(r'(\d+) MB', R(k))] for k in ('item', 'sum', 'buffer')}; steps = [int(x) for x in re.findall(r'step +(\d+)', R('sum'))]
L = [re.sub(r'^\[ *[\d.]+\] ', '', l) for l in R('kill_0').split('\n') if re.search('invoked oom|oom-kill:|Out of memory', l)]; assert len(L) == 3
L[0] = re.sub(r'gfp_mask.*order=0, ', '... ', L[0]); L[1] = L[1].replace('nodemask=(null),cpuset=/,mems_allowed=0,', '...,').replace(',uid=0', ''); L[2] = re.sub(r', UID:0 .*', ' ...', L[2])
V = {'job': esc('\n'.join(job[:-2]).replace('job.sh: line 1:     9 Killed', 'job.sh: line 1:     9 Killed')), 'max': job[-2],
     'free rows': '\n'.join(row([n, num(mem[k]['free']), num(mem[k]['cache']), f"<b>{num(mem[k]['available'])}</b>"]) for n, k in (('at the start', 'free_start'), ('after reading the file', 'free_read'), ('after the trainer took 1,200 MB', 'free_taken'))),
     'who': esc('\n'.join(R('who').split('\n')[:6])), 'way': esc('\n'.join(R('way').split('\n')[:4]) + '\nKilled'),
     'swap 600': passes('swap_600_1'), 'swap 1000': passes('swap_1000_2'), 'swap in': num(round((pin[1] - pin[0]) / 1e6)),
     'score rows': '\n'.join(row([n, num(K0[n][0]), num(K0[n][1]), f'<b>{num(S0[n])}</b>' if n == 'trainer' else num(S0[n]), f'<b>{num(S5[n])}</b>' if n == 'worker' else num(S5[n])]) for n in K0),
     'workers': esc([l for l in R('workers').split('\n') if l.startswith('RuntimeError')][0]), 'log': esc('\n'.join(L)),
     'leak rows': '\n'.join(row([s, *x]).replace('<td>', '<td class=n>') for s, *x in zip(steps, leak['item'], leak['sum'], leak['buffer']))}
narrow = lambda s: '\n'.join(l[:5] + ''.join(f'{x:>10}' if x != 'buff/cache' else '  buff/cache' for x in l[5:].split()) for l in s.split('\n'))   # free's columns, closer together: only spaces go
OUT = {'free_start': narrow(R('free_start')), 'promises_shown': '\n'.join(R('promises').split('\n')[:5])}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('keeps_all.py', 'who.py', 'gives_way.py', 'passes.py', 'promises.py', 'evaluate.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read()
        for tag, d, e in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): x = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: esc(d[m[1]]) if e else d[m[1]], x)
        sys.stdout.write(x)
else:
    data = dict(mem=mem, spare=spare, who=who, way=way, passes=[P('swap_600_1'), P('swap_1000_2')], s0=S0, s5=S5, adj=500 * unit, leak=leak, steps=steps)
    open(H + '/../parts/40_js_om_data.js', 'w').write("// written by src/lesson10/fill.py from the recorded runs; do not edit by hand\nwindow.OMD=" + json.dumps(data, separators=(',', ':')) + ';\n')
