"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_vp_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); num = lambda n: f'{n:,}'
sig = lambda x, d: int(float(f'{x:.{d}g}'))
fr = {m[0]: [int(x) for x in m[1:]] for m in re.findall(r'(\w+): address (\d+) \(0x\w+\) = page (\d+), place (\d+); frame (\d+); byte (\d+) of the memory; holds (\d+)', R('frames'))}
t, e = fr['trainer'], fr['evaluator']; a = t[0]; assert t[:3] == e[:3] and all(f[3] * 4096 + f[2] == f[4] and f[0] == f[1] * 4096 + f[2] for f in (t, e)) and (t[5], e[5]) == (11, 22)
cut = [(a >> s) & 511 for s in (39, 30, 21, 12)]
bits = [f'{a:048b}'[i:i + 9] for i in (0, 9, 18, 27)] + [f'{a:048b}'[36:]]; assert [int(b, 2) for b in bits] == cut + [a & 4095]
tree = '\n'.join(f'<tr><td>{n} list</td><td class="n"><code>{b}</code></td><td class="n">{i}</td><td class="n">{num(2 ** s)} bytes</td></tr>' for n, i, s, b in zip(('first', 'second', 'third', 'fourth'), cut, (39, 30, 21, 12), bits)) + f'\n<tr><td>page: the place</td><td class="n"><code>{bits[4]}</code></td><td class="n">{num(a & 4095)}</td><td class="n"></td></tr>'
W = {}
for l in R('walk').split('\n'): k, h, n = l.split(); W.setdefault((k, h), []).append(int(n))
walk = lambda k, h: st.median(W[k, h]) - st.median(W[k, 'none'])
each = lambda k, h: [a - b for a, b in zip(W[k, h], W[k, 'none'])]     # start by start
rows, cols = each('small', 'rows'), each('small', 'columns'); assert len(rows) == 6 and max(each('huge', 'rows') + each('huge', 'columns')) < 2000 and min(cols) / max(rows) > 300
F = {}
for l in R('far').split('\n'): p, k, r, n = l.split()[:4]; F.setdefault((int(p), k, int(r)), []).append(int(n))
far = lambda p, k: st.median(F[p, k, 10000000]) - st.median(F[p, k, 0]); assert max(F[131072, 'huge', 10000000]) < 20000; k4 = [a - b for a, b in zip(F[4096, 'small', 10000000], F[4096, 'small', 0])]
P = [1024, 2048, 4096, 8192, 16384, 131072]; reach = [(p, sig(far(p, 'small'), 2)) for p in P]
share = lambda n: 'fewer than 1' if n < 95000 else str(round(n / 1e5))
S = [int(x.replace(',', '')) for x in re.findall(r'written, ([\d,]+)', R('sparse'))]
tab = [int(x.replace(',', '')) for x in re.findall(r'([\d,]+) more', R('tables'))]; assert tab[2] == 478 * 4096 and tab[1] in (4096, 8192) and len(tab) == 30 and all(tab[i] == 0 and tab[i + 2] == 478 * 4096 for i in range(0, 30, 3)) and [tab[i + 1] for i in range(0, 30, 3)].count(4096) == 5
M = R('maps').split('\n'); addr = re.search(r'0x\w+', M[0])[0]; mp = [(l[:l.index(' ')], l.split()[1], (l.split() + [''])[3] if len(l.split()) > 3 else '-') for l in M[1:]]
inside = lambda r: int(r.split('-')[0], 16) <= int(addr, 16) < int(r.split('-')[1], 16)
pick = [next(x for x in mp if f(x)) for f in (lambda x: 'python3.13' in x[2] and x[1] == 'r-xp', lambda x: x[2] == '[heap]', lambda x: inside(x[0]), lambda x: 'libc.so' in x[2] and x[1] == 'r-xp', lambda x: x[2] == '[stack]')]
T = {m[0]: int(m[1]) for m in re.findall(r'(\w+):?\s+(\d+)', R('torch_maps'))}
seg = [re.search(r'(\S+\[\d+\]: segfault at \w+) .*?(error \d) in (\w+)', l) for l in R('segfault_log').split('\n') if 'segfault at' in l and 'null_call' not in l]; assert len(seg) == 2 and re.search(r'null_call.*segfault at 0 .*error 14 ', R('segfault_log'))
pk = re.search(r'0x\w+', R('peek'))[0]; assert R('peek').split('\n')[0] == pk + ' 11' and R('peek').endswith('exit 139')
lines = set(re.findall(r'(\d+) lines of strace', R('lookups'))); assert len(lines) == 1; faults = set(re.findall(r'(\d+) faults', R('lookups'))); assert faults == {'4'}
fault = '\n'.join(l for l in R('fault').split('\n') if not l.startswith(('in_box', 'exit'))) + '\nSegmentation fault (core dumped)'
V = {'peek': f'first terminal:\n$ python3 show.py\n{pk} 11\n\nsecond terminal, while the first still waits:\n$ python3 peek.py {pk}\nreading {pk}\nSegmentation fault (core dumped)\n$ echo $?\n139', 'peek addr': pk, 'fault': html.escape(fault),
     'f hex': hex(a), 'f hexcut': hex(a)[:-3] + '|' + hex(a)[-3:], 'f placehex': hex(a)[-3:], 'f pagehex': hex(a)[2:-3], 'f place': num(t[2]), 'f page': num(t[1]), 'f frame t': num(t[3]), 'f frame e': num(e[3]), 'f phys t': num(t[4]), 'f phys e': num(e[4]),
     'look lines': lines.pop(), 'look faults': faults.pop(), 'tree check': f'{bits[1]} is ' + ' + '.join(str(2 ** (8 - i)) for i, b in enumerate(bits[1]) if b == '1') + f' = {cut[1]}', 'reach range': f'{min(k4) / 1e6:.1f} to {max(k4) / 1e6:.1f}', 'seg log': '\n'.join(f'{m[1]} ... {m[2]} in {m[3]}...' for m in seg), 'tree rows': tree, 'tab none': num(tab[0]), 'tab all': num(tab[2]),
     'walk rows': f'{num(round(min(rows), -3))} to {num(round(max(rows), -3))}', 'walk cols': f'{num(round(min(cols), -5))} to {num(round(max(cols), -5))}', 'reach rows': '\n'.join(f'<tr{" class=on" if p == 4096 else ""}><td class="n">{num(p)}</td><td class="n">{p * 4096 / 1e6:.0f} MB</td><td class="n">{num(n)}</td><td class="n">{share(n)}</td></tr>' for p, n in reach), 'reach max': num(reach[-1][1]),
     'sparse small': num(S[0]), 'sparse huge': num(S[1]), 'numpy madvise': next(l for l in R('numpy_asks').split('\n') if l.startswith('madvise')), 'maps n': str(len(mp)), 'maps addr': addr,
     'maps five': html.escape('\n'.join(f'{r:<26} {p}  {n}' for r, p, n in pick)), 'torch ranges': str(T['ranges']), 'torch size': str(round(T['VmSize'] * 1.024e-3)), 'torch rss': str(round(T['VmRSS'] * 1.024e-3))}
OUT = {'two_values': R('two_values')}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('two_values.py', 'show.py', 'peek.py', 'read_only.c', 'look_up.py', 'maps.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): x = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], x)
        sys.stdout.write(x)
else:
    sys.path.insert(0, H + '/../../../src/world'); sys.dont_write_bytecode = True; import small_machine as sm
    data = dict(tables=sm.TABLES, address=dict(two=re.search(r'0x\w+', R('two_values'))[0], peek=pk), reach=[[p, n / 1e5] for p, n in [(16, far(16, 'small'))] + reach[:-1] + [(32768, far(32768, 'small')), reach[-1]]], maps=[list(x) for x in pick], number=addr)
    open(H + '/../parts/40_js_vp_data.js', 'w').write('// written by src/lesson8/fill.py from the recorded runs; do not edit by hand\nwindow.VPD=' + json.dumps(data, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print(json.dumps(V, indent=1))
