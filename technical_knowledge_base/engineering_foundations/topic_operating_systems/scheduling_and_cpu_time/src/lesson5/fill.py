"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_sl_data.js. With files: prints them with @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); sys.dont_write_bytecode = True
med = st.median
# the puzzle: the last of the five rounds
P = [x.strip() for x in re.split(r'^- .*\n', R('puzzle'), flags=re.M) if x.strip()]; assert len(P) == 15; alone, two, wait = P[-3:]; two = '\n'.join(sorted(two.split('\n'), reverse=True)); wait = '\n'.join(sorted(wait.split('\n'), reverse=True))
bars = [[(m[1], float(m[2]), float(m[3])) for m in re.finditer(r'(\w+) +([\d.]+) s on the clock, ([\d.]+) s', x)] for x in (alone, two, wait)]
stops = [re.findall(r'in (\d+) of 2,000 milliseconds; middle length of a stop ([\d.]+) us', l)[0] for l in R('stops').split('\n')]; assert all(a == '2000' for a, _ in stops), stops
stop_us = med(float(b) for _, b in stops)
# a switch: medians over the three starts
T = [tuple(map(float, re.findall(r'write\+read alone ([\d.]+) us.*there and back ([\d.]+) us', l)[0])) for l in R('times').split('\n') if 'there and back' in l]; assert len(T) == 3
one = med(a for a, _ in T); rnd = med(b for _, b in T); diff = round(rnd, 2) - round(2 * one, 2); assert .7 < diff / 2 < .85
C = [[(m[1], int(m[2]), int(m[3]), float(m[4])) for m in re.finditer(r'(\w+) +voluntary +(\d+) +forced +(\d+) +ran [\d.]+ s +ready ([\d.]+) s', x)] for x in re.split(r'^- .*\n', R('switches'), flags=re.M) if x.strip()][:3]
C = [sorted(c, reverse=True) for c in C]; ORDER = {'trainer': 0, 'evaluator': 1, 'notebook': 2}; C = [sorted(c, key=lambda r: ORDER[r[0]]) for c in C]
rows = '\n'.join(f'<tr><td>{w if not i else ""}</td><td>{n}</td><td class="n">{v}</td><td class="n">{f}</td><td class="n">{"<b>%.2f s</b>" % q if q > 1 else "%.3f s" % q if q else "0"}</td></tr>' for w, c in zip(('trainer alone', 'trainer and evaluator', 'trainer and notebook'), C) for i, (n, v, f, q) in enumerate(c))
W = R('wake').split('\n'); k = re.search(r'of 1,000 wake-ups (\d+) at once.* (\d+) within 1 ms, (\d+) within 3 ms, (\d+) later.*it used ([\d.]+)%', W[0]).groups(); now = sorted(int(re.search(r'(\d+) at once', w)[1]) for w in W[:3]); assert k[3] == '0' and all('longest 3.0' in w for w in W[:3])
heavy = sorted(int(x) for x in re.findall(r'1.00 ms of work.*wake-ups (\d+) at once', R('wake'))); assert len(heavy) == 3
S = {}
for m in re.finditer(r'nice 0 and nice +(\d+): .*= ([\d.]+)% and ([\d.]+)%, ratio ([\d.]+)', R('shares')): S.setdefault(int(m[1]), tuple(map(float, m.groups()[1:])))
nice = [(n, *S[n]) for n in (0, 5, 10, 19)]
nrows = '\n'.join(f'<tr><td>nice {n}</td><td class="n">{a:.1f}%</td><td class="n">{b:.1f}%</td><td class="n">{r if r < 20 else "about " + str(round(r))}</td></tr>' for n, a, b, r in [(n, a, b, round(r, 1)) for n, a, b, r in nice])
a19 = re.search(r'alone19 +([\d.]+) s on the clock', R('shares'))[1]
L = {}
for l in R('load').split('\n'):
    if l.startswith('kernel'): cur = l.split()[-1]
    m = re.match(r'at (\d+) s: load ([\d.]+) .*CPUs busy ([\d.]+)% +states (.*)', l)
    if m: L.setdefault(cur, []).append([int(m[1]), float(m[2]), float(m[3]), m[4].strip()])
assert L['busy'][0][1] == L['disk'][0][1] == 1.90 and round(L['busy'][-1][2]) == 75 and round(L['disk'][-1][2]) == 0, L
assert L['busy'][-1][3] == 'R R R' and L['disk'][-1][3] == 'D D D', L
tw = [re.findall(r'the other CPU ' + w + r'\n\w+ +([\d.]+) s on the clock, ([\d.]+) s', R('twin')) for w in ('idle', 'busy')]; assert all(a == b for x in tw for a, b in x); TW = [f'{med(float(b) for _, b in x):.1f}' for x in tw]
# three busy programs on two CPUs: every start on the PC, the typical one (its fastest program is the middle one of all starts), and the virtual machine
def three(f): return [sorted(((float(a), int(b)) for a, b in re.findall(r'program \d: ([\d.]+) s .* moved (\d+) times', x)), reverse=True) for x in re.findall(r'- 3 programs, 2 CPUs\n((?:  .*\n?)+)', R(f) + '\n')]
pc, vm = three('moves'), three('guest_moves'); assert len(pc) == 18 and len(vm) == 8 and all([a for a, _ in x] == [3.0, 1.5, 1.5] and max(b for _, b in x) <= 1 for x in vm); typ = sorted(pc)[9]; f3 = lambda x: ' s, '.join(f'{a:.2f}' for a, _ in x) + ' s'
MV = {'three pc': f3(typ), 'three pc moves': ', '.join(str(b) for _, b in typ), 'three vm': f3(vm[0]), 'three lo': f'{min(a for x in pc for a, _ in x):.2f}', 'three hi': f'{max(a for x in pc for a, _ in x):.2f}', 'three near': str(sum(max(a for a, _ in x) < 2.9 for x in pc))}
V = {'p alone': alone, 'p two': two, 'p wait': wait, 'stops': 'milliseconds with such a stop: 2,000 of 2,000', 'stop us': f'{stop_us:.1f}', 'two T': str(C[1][0][2]), 'two E': str(C[1][1][2]), 'round': f'{rnd:.2f}', 'twice': f'{2 * one:.2f}', 'diff': f'{diff:.2f}', 'sw': f'{diff / 2:.1f}',
     'count rows': rows, 'alone forced': str(C[0][0][2]), 'wait forced': str(C[2][0][2]), 'wait vol': str(C[2][1][1]), 'wake now': str(now[1]), 'wake late': str(1000 - now[1]), 'wake lo': str(now[0]), 'wake hi': str(now[2]), 'wake cpu': f'{float(k[4]):.1f}', 'heavy lo': str(heavy[0]), 'heavy hi': str(heavy[2]), 'twin idle': TW[0], 'twin busy': TW[1], **MV, 'nice rows': nrows, 'alone19': a19,
     'load busy': f'{L["busy"][-1][1]:.2f}', 'load disk': f'{L["disk"][-1][1]:.2f}', 'load first': '1.90'}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('busy.py', 'keys.py')}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        t = open(f).read(); t = re.sub(r'@@FILE ([^@]+)@@', lambda m: html.escape(FILES[m[1]], quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    sys.path.insert(0, H + '/../../../src/world'); import small_machine as sm
    cut = lambda r: [{k: x[k] for k in ('cpu', 'who', 'start', 'end')} for x in r]
    a, b, c = sm.share_cpu(sm.WORK), sm.share_cpu(sm.WORK, 3), sm.share_cpu(sm.WORK, 3, 2)
    def sleeps(runs): e = [x['end'] for x in runs if x['who'] == 'notebook'][:2]; return [[t, t + 5] for t in e]
    # who wakes goes first: worked out by hand, checked by check_numbers.py
    first = [('trainer', 0, 3), ('evaluator', 3, 6), ('notebook', 6, 7), ('trainer', 7, 10), ('evaluator', 10, 12), ('notebook', 12, 13), ('trainer', 13, 16), ('evaluator', 16, 18), ('notebook', 18, 19), ('trainer', 19, 23)]
    first = [dict(cpu=0, who=w, start=s, end=e) for w, s, e in first]
    def queue(runs, asleep=()):   # who stands in the queue when; the front is the one that runs next
        segs = []
        for t in range(max(x['end'] for x in runs)):
            q = []
            for n in dict.fromkeys(x['who'] for x in runs):
                nxt = [x['start'] for x in runs if x['who'] == n and x['start'] > t]
                if nxt and not any(x['who'] == n and x['start'] <= t < x['end'] for x in runs) and not (n == 'notebook' and any(a <= t < z for a, z in asleep)): q.append((min(nxt), n))
            q = [n for _, n in sorted(q)]
            if segs and segs[-1][2] == q: segs[-1][1] = t + 1
            else: segs.append([t, t + 1, q])
        return [s for s in segs if s[2]]
    d = dict(bars=bars, fcfs=dict(runs=cut(a['runs']), asleep=sleeps(a['runs']), queue=queue(a['runs'], sleeps(a['runs']))), rr=dict(runs=cut(b['runs']), asleep=sleeps(b['runs']), queue=queue(b['runs'], sleeps(b['runs']))), first=dict(runs=first, asleep=sleeps(first), queue=queue(first, sleeps(first))), two=cut(c['runs']), twoq=queue(c['runs'], sleeps(c['runs'])), counts=C, three=[[a for a, _ in typ], [a for a, _ in vm[0]]], nice=nice, load={k: [r[:2] for r in v] for k, v in L.items()})
    open(H + '/../parts/40_js_sl_data.js', 'w').write('// written by src/lesson5/fill.py from the recorded runs; do not edit by hand\nwindow.SLD=' + json.dumps(d, separators=(',', ':')) + ';\n')
    if 'show' in os.environ: print({k: v for k, v in V.items() if len(v) < 60})
