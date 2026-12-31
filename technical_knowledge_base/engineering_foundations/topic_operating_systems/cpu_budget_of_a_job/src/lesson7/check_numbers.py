"""The numbers written by hand in the text against the recorded runs (out/*.txt), and plain arithmetic.  python3 lesson7/check_numbers.py"""
import html, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); sys.dont_write_bytecode = True
s = open(H + '/../../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-more"')]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(td|th|p|li|h\d)>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S))))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
def finish(threads, work, cpus, at=0):   # clock until `threads` pieces of `work` ms are done, budget cpus*100 per 100 ms, arriving `at` ms into a period
    now, left, budget = at, work, cpus * 100
    while left > 1e-9:
        end = (now // 100 + 1) * 100; can = min(left, budget / threads, end - now); now += can; left -= can; budget -= can * threads
        if left > 1e-9: now, budget = end, cpus * 100
    return now - at
w = [tuple(map(float, x)) for x in re.findall(r'threads: 100 steps in ([\d.]+) s, ([\d.]+) s', D('wide'))]; many, two = w[::2], w[1::2]
ok('puzzle', all(c > 3 * d for (c, _), (d, _) in zip(many, two)) and all(1.8 < u / c < 2.1 for c, u in w), 'more than three times slower')
ok('steps per period', all(200 / (u * 10) > 6 for _, u in two) and all(1 < 200 / (u * 10) < 2 for _, u in many), 'more than 6 steps, with 16 threads for fewer than 2')
st = [tuple(map(int, x)) for x in re.findall(r'nr_periods (\d+)\nnr_throttled (\d+)', D('wide'))]; ok('every period of the loop', all(a == b for a, b in re.findall(r'threads 16 waiting default.*stopped (\d+) of (\d+)', D('sweep'))) and all(p < 100 for p, _ in st), 'for a program that ran for less than ten')
ok('by hand', finish(8, 25, 2) == 25 and finish(8, 40, 2) == 115 and finish(8, 40, 2, 75) == 40 and finish(8, 40, 2, 50) == 65, '25 + 75 + 15 = 115 ms', '65 ms if it arrives 50 ms later'); ok('average', round(320 / 410, 2) == .78 and round(100 * 320 / 410 / 2) == 39, 'are 0.78 CPUs. That is 39%')
q = [list(map(int, l.split(':')[1].split())) for l in D('request').split('\n') if 'ms per request' in l]; ok('requests', all(max(x) <= 118 and min(x) >= 40 for x in q[:3]) and max(q[4]) < 50 and max(q[3]) < 50)
seen = D('seen').split('\n'); f = lambda l, k: int(re.search(k + r' (\d+)', l)[1]); ok('settings', [f(seen[3], k) for k in ('numpy', 'torch', 'nproc')] == [2, 2, 2] and (f(seen[4], 'os.cpu_count'), f(seen[4], 'os.process_cpu_count'), f(seen[4], 'numpy'), f(seen[4], 'torch')) == (2, 2, 32, 16) and (f(seen[5], 'numpy'), f(seen[5], 'torch')) == (2, 16) and f(seen[1], 'nproc') == 32, 'with OMP_NUM_THREADS=2 NumPy started 2 threads, and so did PyTorch', 'OPENBLAS_NUM_THREADS=2 changed only NumPy', 'both functions answered 2')
sw = [(int(a), float(b), float(c), float(d)) for a, b, c, d in re.findall(r'threads (\d+) waiting default.*?, ([\d.]+) steps/s, CPU ([\d.]+) s.*middle ([\d.]+) ms', D('sweep'))]; runs = [sw[i:i + 6] for i in range(0, 18, 6)]
ok('two is best, in each start', all(max(r, key=lambda x: x[1])[0] == 2 for r in runs)); ok('three threads always stopped', all(a == b for a, b in re.findall(r'threads 3 waiting default.*stopped (\d+) of (\d+)', D('sweep'))), 'With 3 the job is stopped in every period')
ok('the median lies, in each start', all(r[4][3] < .7 * r[1][3] and r[4][1] < .65 * r[1][1] for r in runs), 'about half as long as with 2 threads')
p = [float(x) for x in re.findall(r'threads 16 waiting passive.*CPU ([\d.]+)', D('sweep'))]; a = sorted(r[5][2] for r in runs)[1]; ok('passive', .4 < sorted(p)[1] / a < .62 and all(x > 1.5 * r[1][2] for x, r in zip(p, runs)), 'about half of the CPU time is gone')
m = re.findall(r'^set: ?(.*)\n(trainer.*)\nusage_usec (\d+)', D('many'), flags=re.M); cnt = lambda l: list(map(int, re.findall(r'\d+', l))); u = {}; [u.setdefault(e, []).append(int(x) / 1e6) for e, _, x in m]; both = [e for e in u if 'OPENBLAS' in e and 'WAIT' in e][0]
ok('waiting in two pools', max(u[both]) < .35 * min(u['']), 'most of the CPU time is gone')
ok('threads', all(cnt(l) == ([5, 3, 3, 3, 3] if e == '--env=OMP_NUM_THREADS=1' else [20, 34, 34, 34, 34]) for e, l, _ in m), '20 + 4 × 34 = 156 threads', 'Now there are 17 threads')
ok('loader by hand', (64 / 20, 84 / 2, 84 / 20) == (3.2, 42, 4.2), '64 / 20 = 3.2', '84 ms / 2 CPUs = 42 ms per step', '84 ms / 20 ms = 4.2 CPUs')
ld = {}; X = re.split(r'limit (\d)\n', D('loader'))[1:]
for n, x in zip(X[::2], X[1::2]):
    for r in re.findall(r'workers (\d+): ([\d.]+) .*?queue (\d+)%, asleep -?(\d+)%', x): ld.setdefault((int(n), int(r[0])), []).append(tuple(map(float, r[1:])))
ok('loader', all(39 <= r[0] <= 50 for k in (2, 3, 4, 6) for r in ld[2, k]) and all(r[2] > 60 for r in ld[8, 1]) and all(r[1] <= 5 for k in range(5) for r in ld[8, k]) and all(r[2] < 20 for r in ld[2, 4]), 'From 2 workers on nothing improves any more')
g = re.findall(r'^(.+); (both|alone): job (\d+)%  other (\d+)%', D('share'), flags=re.M); want = {('weights 100 and 100', 'both'): 50, ('weights 300 and 100', 'both'): 75, ('limit 0.3 CPU', 'both'): 30, ('limit 0.3 CPU', 'alone'): 30, ('weights 100 and 100', 'alone'): 100, ('weights 300 and 100', 'alone'): 100}; ok('shares', len(g) == 18 and all(abs(int(j) - want[a, b]) <= 1 for a, b, j, _ in g), 'the job gets 300 / 400 = 75%')
e = [tuple(map(float, x)) for x in re.findall(r'alone: ([\d.]+).*\nwith an evaluator: ([\d.]+) ms per step; evaluator ([\d.]+) CPUs.*\nevaluator at nice 10: ([\d.]+)', D('evaluator'))]
ok('evaluator', len(e) == 3 and all(90 < a < 95 and 103 < b < 108 and .45 < c < .52 and abs(d - b) < 3 for a, b, c, d in e) and round(50 / (4 / 8.4)) == 105, '4 / 8.4 = 48%', '50 / 0.476 = 105 ms')
z = [float(x) for x in re.findall(r'middle ([\d.]+) ms', D('spin'))]; ok('spin', all(3.7 < x < 4.4 for x in z[:3]) and z[3] < .02, 'for about 4 ms'); ok('pins', f(seen[7], 'torch') == 16 and f(seen[7], 'affinity') == 20 and f(seen[9], 'torch') == 8, 'Pinned to 20 CPUs it still started 16, pinned to 8 CPUs it started 8')
import math; W = lambda s: math.ceil(10 ** (math.log2(s) ** 2 / 612 + 125 * math.log2(s) / 612 - 7 / 34)); ok('share', (W(256), W(512), W(1024)) == (35, 59, 100) and round(5900 / 159) == 37 and round(32 * 59 / 159) == 12, '59 / (59 + 100) = 37% of 32 CPUs = about 12 CPUs')
ok('steps per period', all(2.5 < 200 / (r[4][2] * 10) < 4.2 for r in runs) and all(1.3 < 200 / (r[5][2] * 10) < 2.5 for r in runs), 'only about two steps fit'); ok('two processes', finish(2, 160, 2) == 160, 'every request takes 160 ms'); ok('stop of 16', 100 - 200 / 16 == 87.5, 'stopped for 87.5')
v = re.findall(r'threads (\d+) waiting (\w+).*?, ([\d.]+) steps/s, CPU ([\d.]+) s, stopped (\d+)', D('passive')); w3 = lambda n, p, i: sorted(float(x[i]) for x in v if x[0] == n and x[1] == p)[1]; ok('three at limit 4', abs(w3('3', 'passive', 3) / w3('2', 'passive', 3) - 1) < .15 and w3('3', 'default', 3) > 1.25 * w3('2', 'default', 3) and w3('3', 'default', 2) < 1.2 * w3('2', 'default', 2) and w3('8', 'passive', 2) < w3('8', 'default', 2), 'three threads were hardly faster than two')
ok('twins', round(2 * 2.2 / 3.7, 1) == 1.2, '2 × 2.2 / 3.7 = 1.2'); ok('part 2', (320 + 50, 370 / 4, 320 / 50, 370 / 50) == (370, 92.5, 6.4, 7.4), '370 / 4 = 92.5 ms per step')
ok('checks', 400 / 16 == 25 and 8 * 64 == 512 and 300 / 50 == 6, '400 / 16 = 25'); ok('weight 39', round(1 + 1022 * 9999 / 262142) in (39, 40) and round(4203 / 63.46, 1) == 66.2 and round(24.2 * 1.39, 1) == 33.6 and round(3900 / 59, 1) == 66.1, '66.2% for the first'); print('     weight by the old line:', 1 + 1022 * 9999 / 262142)
l4 = [max(((float(r), int(n)) for n, r in re.findall(r'threads (\d+) waiting default.*?, ([\d.]+) steps/s', x)))[1] for x in re.findall(r'limit 4\n((?:threads.*\n)+)', D('sweep4'))]; ok('limit 4', sorted(l4) == [4, 4, 5], 'in one of the three starts it was 5')
print('problems', len(bad)); raise SystemExit(bool(bad))
