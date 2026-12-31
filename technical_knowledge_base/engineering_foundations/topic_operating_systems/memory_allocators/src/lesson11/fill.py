"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_ma_data.js. With files: prints them with @@OUT name@@ (real output, as text), @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); num = lambda n: f'{n:,}'; I = lambda s: int(s.replace(',', ''))
row = lambda cells, on=False: f'<tr{" class=on" if on else ""}>' + ''.join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(cells)) + '</tr>'
pz = [I(x) for x in re.findall(r'([\d,]+) MB in frames', R('puzzle'))]; assert len(pz) == 5 and R('puzzle_again') == R('puzzle') + '\n' + R('puzzle')
kp = {I(k): [int(a), int(b), int(c)] for k, a, b, c in re.findall(r'kept +([\d,]+): +(\d+) MB when full, +(\d+) after freeing, +(\d+) after', R('keep'))}; assert len(kp) == 6
wy = {w: [re.search(r'([\d.]+) MB', R('two_ways_' + w))[1], sum(int(n) for n in re.findall(r'^ +(\d+) (?:brk|mmap)', R('two_ways_' + w), re.M))] for w in ('library', 'kernel')}; mm = int(re.search(r'(\d+) mmap', R('two_ways_kernel'))[1])
ho = re.findall(r'([\d,]+) x +([\d,]+) bytes: +(\d+) MB', R('holes')); assert [h[2] for h in ho] == ['2', '0', '0', '191']
nm = [int(x) for x in re.findall(r'\+ *(\d+) MB', R('names'))]; ar = [int(x) for x in re.findall(r'= +(\d+);', R('arenas'))]; assert len(nm) == 4 and len(ar) == 5 and ar[0] < 6; ar = ar[1:]
th = {k: [int(x) for x in re.findall(r'(\d+) MB', R(f))] for k, f in (('many', 'threads'), ('one', 'threads_one'))}
sv = {k: [[int(x) for x in m] for m in re.findall(r'round +(\d+): +(\d+) MB in frames, +(\d+) MB alive', R('service_' + k))] for k in ('leak', 'cache', 'holes')}; tr = {k: int(re.search(r'malloc_trim: +(\d+)', R('service_' + k))[1]) for k in sv}
ot = {}
for k in ('glibc', 'tcmalloc', 'mimalloc', 'jemalloc'):
    L = R('other_' + k); runs = lambda m, e: [[int(x) for x in r.split()] for r in re.findall(rf'^{m} {e} ([\d ]+)$', L, re.M)]; A = {(m, e): list(zip(*runs(m, e))) for m in ('mixed', 'asleep') for e in (10, 0)}; assert all(len(c) == 3 for v in A.values() for c in v)
    ot[k] = dict(full=A['mixed', 0][0], nine=A['mixed', 10][3], freed=A['mixed', 0][1], working=A['mixed', 0][3], asleep=A['asleep', 0][3], threads=int(re.search(r'(\d+) MB', L)[1]), usable=int(re.search(r'1,033: (\d+)', L)[1]))
span = lambda v: str(v[0]) if min(v) == max(v) else f'{min(v)} to {max(v)}'
V = {'ways rows': '\n'.join([row(['objects, from the C library', num(wy['library'][1]), wy['library'][0] + ' MB'], True), row(['a mapping each, from the kernel', num(mm), wy['kernel'][0] + ' MB'])]),
     'holes rows': '\n'.join(row([f'{n} objects of {s} bytes', f'{I(n) * I(s) // 1000000} MB', f'<b>{m} MB</b>'], m == '191') for n, s, m in ho if s != '9,400'),
     'keep rows': '\n'.join(row([t, *kp[k]], k == 20000) for t, k in (('none', 0), ('only the last one', 1), ('every 100th (2,000)', 2000), ('every 10th (20,000)', 20000), ('every 4th (50,000)', 50000))),
     'names rows': '\n'.join(row([t, f'{n} MB', a], i == 1) for i, (t, n, a) in enumerate(zip(('1,000,000 names', '100 names kept', 'after <code>malloc_trim</code>', 'none kept'), nm, ar))),
     'other rows': '\n'.join(row([k, *[span(o[c]) for c in ('full', 'nine', 'freed', 'working', 'asleep')], o['threads']], k == 'glibc') for k, o in ot.items()),
     'service rows': '\n'.join(row([sv['leak'][i][0], *[x for k in sv for x in sv[k][i][1:]]]) for i in range(5)).replace('<td>', '<td class=n>'),
     'again calls': html.escape('\n'.join(l for l in R('again_calls').split('\n')[:6])), 'who grew': html.escape(R('who_grew').replace('/tmp/', ''))}
OUT = {n: R(n) for n in ('puzzle', 'reuse', 'again_1000000', 'again_100000000', 'threads', 'threads_one')}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('puzzle.py', 'two_ways.py', 'reuse.c', 'keep.py', 'again.py', 'names.py', 'threads.py', 'who_grew.py', 'holes.py', 'service.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        x = open(f).read()
        for tag, d, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0)): x = re.sub('@@' + tag + r' ([^@]+)@@', lambda m: html.escape(d[m[1]], quote=False) if esc else d[m[1]], x)
        sys.stdout.write(x)
else:
    N = json.load(open(H + '/../../../src/world/numbers.json'))['by_hand (the small machine)']['lesson 11']
    data = dict(puzzle=pz, need=[pz[0], pz[1], round(pz[0] + 20000 * 1033 / 1e6), round(pz[0] + 20000 * 1033 / 1e6) + 200, round(pz[0] + 20000 * 1033 / 1e6)], keep=kp, heap=N, threads=th, service=sv, trim=tr, other=ot)
    open(H + '/../parts/40_js_ma_data.js', 'w').write('// written by src/lesson11/fill.py from the recorded runs and the course\'s small machine; do not edit by hand\nwindow.MAD=' + json.dumps(data, separators=(',', ':')) + ';\n')
