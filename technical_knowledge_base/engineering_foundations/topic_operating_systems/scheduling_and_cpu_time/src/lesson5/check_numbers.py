"""The numbers written by hand in the text against the recorded runs (out/*.txt), the small machine and plain arithmetic.  python3 lesson5/check_numbers.py"""
import html, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); sys.dont_write_bytecode = True; sys.path.insert(0, H + '/../../../src/world'); import small_machine as sm
s = open(H + '/../../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(td|th|p|li|h\d)>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S))))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
def first(work, slice_ms):   # who wakes goes first: takes the CPU at once; the one that had to stop goes to the end
    todo = {n: [list(p) for p in w] for n, w in work.items()}; q = list(work); wake = {}; on = None; end = {}; runs = []; t = 0
    while len(end) < len(work):
        up = [n for n, w in wake.items() if w == t]; [wake.pop(n) for n in up]
        if on:
            n, a = on
            if todo[n][0][0] == 0:
                runs.append((n, a, t)); p = todo[n].pop(0); on = None
                if todo[n]: wake[n] = t + p[1]
                else: end[n] = t
            elif up or (t - a == slice_ms and q): runs.append((n, a, t)); q.append(n); on = None
        q = up + q
        if not on and q: on = (q.pop(0), t)
        if on: todo[on[0]][0][0] -= 1
        t += 1
    return runs, end
a, b, c = sm.share_cpu(sm.WORK), sm.share_cpu(sm.WORK, 3), sm.share_cpu(sm.WORK, 3, 2); o = ('trainer', 'evaluator', 'notebook'); g = lambda r, k: tuple(r[k][n] for n in o)
ok('first come', g(a, 'end') == (13, 20, 33) and g(a, 'longest_wait') == (0, 13, 20) and a['switches'] == 2, 'trainer 13 22 0 4', '2 under the first rule, 9 with slices')
ok('slices', g(b, 'end') == (22, 18, 23) and g(b, 'longest_wait') == (4, 4, 6) and b['switches'] == 9, 'evaluator 20 18 13 4', 'notebook 33 23 20 6')
ok('two CPUs', g(c, 'end') == (13, 8, 16), 'two CPUs 13 8 16', 'one CPU 22 18 23')
fr, fe = first(sm.WORK, 3); d = open(H + '/../parts/40_js_sl_data.js').read(); import json; F = json.loads(d[d.index('=') + 1:d.rindex(';')])['first']['runs']
ok('who wakes goes first', [(r['who'], r['start'], r['end']) for r in F] == fr and fe == dict(trainer=23, evaluator=18, notebook=19), 'who wakes goes first 0 ms 19 18 23', 'who wakes goes to the end 4 ms 23 18 22'); print('     ', fr)
def eq(slice_ms): r = sm.share_cpu({k: [(6, 0)] for k in 'abc'}, slice_ms); return sorted(r['end'].values())
ok('three equal jobs', eq(None) == [6, 12, 18] and eq(3) == [12, 15, 18], 'done at 6, 12 and 18', 'done at 12, 15 and 18')
w = D('watch'); r = [tuple(map(float, x)) for x in re.findall(r'ran ([\d.]+) s, ready without a CPU ([\d.]+) s, asleep (-?[\d.]+)', w)]
ok('three states', all(abs(x - 1.5) < .01 and abs(y - 1.5) < .01 for i in (0, 1, 3, 4, 6, 7) for x, y, _ in [r[i]]) and all(r[i][0] == .001 and r[i][1] == .003 for i in (2, 5, 8)) and all("{'R': 14" in l for l in w.split('\n') if l.startswith('trainer')), 'trainer 1.50 s 1.50 s 0', 'notebook 0.001 s 0.003 s 3.00 s', 'looked about 1,400 times')
p = re.findall(r'(\w+) +([\d.]+) s on the clock, ([\d.]+) s', D('puzzle')); n = [p[i:i + 5] for i in range(0, 25, 5)]
ok('puzzle, all five rounds', all(1.8 < float(x[k][1]) / float(x[k][2]) < 2.1 for x in n for k in (1, 2)) and all(float(y[1]) == 2.0 and float(y[2]) == 0 for x in n for y in x if y[0] == 'notebook') and all(abs(float(x[k][1]) - float(x[k][2])) < .15 for x in n for k in (0, 3, 4) if x[k][0] == 'trainer'))
three = lambda f: [sorted(map(float, re.findall(r'program \d: ([\d.]+)', x)), reverse=True) for x in re.findall(r'- 3 programs, 2 CPUs\n((?:  .*\n?)+)', D(f))]; pc, vm = three('moves'), three('guest_moves'); near = [m for m in pc if m[0] < 2.9]
ok('three on two', len(pc) == 18 and len(near) == 16 and min(min(m) for m in near) >= 1.5 and max(max(m) for m in near) <= 2.6 and vm == [[3.0, 1.5, 1.5]] * 8, 'in 16 of 18 starts each got between 1.5 and 2.6 s', 'one of 18 starts) 2.25 s, 1.96 s, 1.80 s', 'all 8 starts) 3.00 s, 1.50 s, 1.50 s')
tu = {(int(a), int(b)): (int(k), float(m)) for a, b, k, m in re.findall(r'against nice +(\d+): nice +(\d+) ran +\d+ ms in +(\d+) turns, +([\d.]+) ms', D('turns'))}
ok('turns', all(2.8 < tu[n, n][1] < 3.2 for n in (5, 10, 19)) and round(tu[10, 0][0] * tu[10, 0][1] / tu[10, 10][0]) == 27, 'for about 27 ms between two of them', 'stay as long as before, 3 ms'); g = D('guest_turns'); ok('guest turns', 'CONFIG_HZ=250' in g and g.count(' 4.0 ms per turn') == 2, '250 ticks a second, and a turn lasts 4 ms')
th = D('threads').split('\n'); ok('threads', '[5, 0, 0, 0, 0, 0, 0, 0]' in th[1] and '[5, 5, 5, 5, 5, 5, 5, 5]' in th[2] and '[1, 4, 4, 4, 4, 4, 4, 4]' in th[3] and '[1, 1, 1, 1, 1, 1, 1, 1]' in th[4], 'PyTorch process with 8 threads, one had the new number and seven kept 0')
tw = [float(x) for x in re.findall(r'([\d.]+) s of CPU', D('twin'))]; ok('twin', sorted(tw[0::2])[1] == 2.2 and sorted(tw[1::2])[1] == 3.7, 'needed 3.7 s of CPU time instead of 2.2')
gs = re.findall(r'nice 0: ([\d.]+)%', D('guest_sessions')); ok('guest sessions', all(90 <= float(x) < 90.5 for x in gs[0::2]) and gs[1::2] == ['50.0', '50.0'], 'about 90% and 10% when they were started in one session')
sw = float(re.search(r'costs about ([\d.]+) µs', t)[1]); ok('share of a switch', sw / 3000 < 1 / 3000 and sw / 3003 < .001 and round(100 * sw / 10) == 8, 'less than one part in 3,000', 'about 8%', '399 × 3 ms, about 1.2 seconds'); ok('399 x 3', round(399 * 3 / 1000, 1) == 1.2)
k = dict((int(a), float(b)) for a, b in re.findall(r'nice +(\d+): trainer.*ratio ([\d.]+)', D('shares'))); ok('nice', 2.9 < k[5] < 3.2 and 9 < k[10] < 9.5 and round(100 * k[10] / (k[10] + 2)) == 82, '9 of 11 parts, about 82%')
ok('sessions', len(set(re.findall(r'nice 15: ([\d.]+)', D('sessions')))) == 1)
e = 1884 / 2048; ok('load average', round(e, 2) == .92 and round(3 * (1 - e ** 12), 2) == 1.90, '3 × (1 - 0.9212) = 1.90')
ok('own counters', 'voluntary_ctxt_switches' in D('own')); ok('333 per second', 1000 // 3 == 333, '333 forced switches per second')
print('problems', len(bad)); raise SystemExit(bool(bad))
