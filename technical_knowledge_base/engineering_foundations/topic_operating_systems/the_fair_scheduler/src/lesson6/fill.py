"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_fs_data.js. With files: prints them with @@V name@@ (one value or table rows) and @@FILE name@@ (a program of this folder) filled in."""
import html, json, os, re, statistics as st, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); sys.dont_write_bytecode = True; sys.path.insert(0, H); import rules68
def blocks(n): return [(h, b.strip()) for h, b in re.findall(r'^- (.*)\n((?:(?!- ).*\n?)+)', R(n) + '\n', flags=re.M)]
cpu = lambda b: {m[0]: float(m[1]) for m in re.findall(r'(\w+) +([\d.]+) s of CPU time', b)}
# puzzle: all rounds must agree; the page prints the first
P = blocks('puzzle'); assert len(P) == 6 and all(b == P[i % 2][1] for i, (_, b) in enumerate(P)), P
N = {}
for h, b in blocks('nice'): N.setdefault(tuple(int(x.split(':')[1]) for x in h.split()), []).append(cpu(b))
Z = {k: {n: st.median(r[n] for r in v) for n in v[0]} for k, v in N.items()}
nrows = '\n'.join(f'<tr><td>{a} and {b}</td><td class="n">{Z[a, b]["trainer"]:.2f} s</td><td class="n">{Z[a, b]["evaluator"]:.2f} s</td></tr>' for a, b in ((0, 1), (0, 5), (5, 10), (10, 15)))
v = re.findall(r'(\w+) +weight (\d+)  CPU time \+([\d.]+) ms  virtual runtime \+([\d.]+) ms', R('vclock'))[:2]
vrows = '\n'.join(f'<tr><td>{n}</td><td class="n">{w}</td><td class="n">{float(c):,.0f} ms</td><td class="n"><b>{float(x):,.0f} ms</b></td></tr>' for n, w, c, x in v)
# how often a program was switched out: the simulation of rules68.py against the first of the three runs
T = {}
for h, b in blocks('turns'): T.setdefault(tuple(map(int, h.split()[1:])), [int(x) for x in re.findall(r'switched out (\d+) times', b)])
trows = ''
for k in ((0, 0), (0, 5), (0, 0, 5)):
    ts, _, _ = rules68.run(rules68.B(*k), 6000); trows += f'<tr><td>{", ".join(map(str, k))}</td><td class="n">{", ".join(str(x["forced"]) for x in ts)}</td><td class="n">{", ".join(map(str, T[k]))}</td></tr>\n'
W = {}
for w, now, long, c in re.findall(r'([\d.]+) ms of work after each sleep: of 1,000 wake-ups (\d+) at once.*longest ([\d.]+) ms; it used ([\d.]+)%', R('wake')): W.setdefault(float(w), []).append((int(now), float(long), float(c)))
assert all(len(x) == 3 for x in W.values()) and max(max(a for a, _, _ in x) - min(a for a, _, _ in x) for x in W.values()) == 9
wrows = '\n'.join(f'<tr><td>{w:g} ms</td><td class="n"><b>{sorted(a for a, _, _ in x)[1]}</b></td><td class="n">{max(b for _, b, _ in x):.1f} ms</td><td class="n">{st.median(c for _, _, c in x):.1f}%</td></tr>' for w, x in sorted(W.items()))
once = lambda t: sorted(map(int, re.findall(r'wake-ups (\d+) at once', t)))[1]
G = {h: b for h, b in blocks('guest_wake')}; assert 'is now 100000 ns' in G['asked for 0.1 ms'] and 'is now 2800000 ns' in R('ask')
late = lambda t: sorted(map(int, re.findall(r'within 3 ms, (\d+) later', t)))[1]; part = lambda t: st.median(map(float, re.findall(r'it used ([\d.]+)%', t)))
arows = '\n'.join(f'<tr><td>{n}</td><td class="n"><b>{late(G[k])}</b></td><td class="n">{part(G[k]):.1f}%</td></tr>' for n, k in (('the usual one (2.1 ms)', 'not asked'), ('0.1 ms, asked for', 'asked for 0.1 ms')))
Q = {h: re.findall(r'(\w+) +([\d.]+) s of CPU time, longest time without the CPU (\d+) ms', b) for h, b in blocks('guest_realtime')}
rrows = '\n'.join(f'<tr><td>{t}</td><td class="n">{Q[k][0][1]} s</td><td class="n">{Q[k][1][1]} s</td><td class="n">{Q[k][1][2]} ms</td></tr>' for k, t in (('ordinary', 'an ordinary program'), ('real-time', 'a real-time program')))
# the hand-made schedule (weights 7, 2, 1; turns of 14 ms), and the older rule
def small(old=False):
    w, x, d, out, t = dict(trainer=7, evaluator=2, notebook=1), dict(trainer=0, evaluator=0, notebook=0), dict(trainer=2, evaluator=7, notebook=14), [], 0
    while True:
        V = t / 10; can = [n for n in w if x[n] <= V]; n = min(w, key=lambda i: x[i]) if old else min(can, key=lambda i: d[i])
        out.append(dict(t=t, V=V, v=list(x.values()), d=list(d.values()), owed=[round(w[i] * (V - x[i]), 1) for i in w], can=[i in can for i in w], who=n))
        if t == 140: return out
        t += 14; x[n] += 14 // w[n]; d[n] = x[n] + 14 // w[n]
S = small(); f = lambda q: ', '.join(f'{y:g}' for y in q)
srows = '\n'.join(f'<tr><td class="n">{s["t"]}</td><td class="n">{s["V"]:g}</td><td class="n">{f(s["v"])}</td><td class="n">{f(s["d"])}</td><td class="n">{f(s["owed"])}</td><td>{s["who"]}</td></tr>' for s in S[:-1])
V = {'p nice': P[0][1], 'p late': P[1][1], 'nice rows': nrows, 'v rows': vrows, 'turn rows': trows, 'wake rows': wrows, 'ask rows': arows, 'pc usual': str(sorted(a for a, _, _ in W[.4])[1]), 'pc asked': str(once(R('ask'))), 'rt rows': rrows, 'sched rows': srows}
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('share.py', 'by_hand.py')}
if len(sys.argv) > 1:
    for g in sys.argv[1:]:
        t = open(g).read(); t = re.sub(r'@@FILE ([^@]+)@@', lambda m: html.escape(FILES[m[1]], quote=False), t); sys.stdout.write(re.sub(r'@@V ([^@]+)@@', lambda m: V[m[1]], t))
else:
    def credit(work):   # what the sleeper is owed over the first 140 ms, and its wake-ups: [when, waited]
        ts, picks, books = rules68.sleeper(work, until=400); pts, state = [], None
        for t, l, on, run in books:
            if t > 140: break
            pts.append([round(t, 2), round(l, 3), 2 if run else 1 if on else 0])
        keep = [p for i, p in enumerate(pts) if i in (0, len(pts) - 1) or p[2] != pts[i - 1][2] or p[2] != pts[i + 1][2]]
        ups = [p[0] for i, p in enumerate(pts) if i and pts[i - 1][2] == 0 and p[2]]
        return dict(line=keep, ups=[[u, round(float(w), 2)] for u, w in zip(ups, ts[2]['waits'])])
    def moment(work, i):   # the i-th wake-up: when, what everybody is owed, does the woken program get the CPU at once
        t, o, _, first = rules68.sleeper(work, until=400)[0][2]['log'][i]; return dict(t=round(t), owed=[round(o[n], 1) for n in ('trainer', 'evaluator', 'notebook')], first=first)
    runs = lambda s: [dict(cpu=0, who=x['who'], start=x['t'], end=x['t'] + 14) for x in s[:-1]]
    d = dict(sched=S, eevdf=runs(S), cfs=runs(small(True)), parts=[[' and '.join(map(str, k)) if len(k) < 3 else ', '.join(map(str, k)), list(Z[k].values()) if len(k) < 3 else [Z[k][n] for n in ('trainer', 'evaluator', 'notebook')]] for k in ((0, 1), (0, 5), (5, 10), (10, 15), (0, 5, 10))], credit=[credit('0.02'), credit('1')], wake=[moment('0.02', 10), moment('1', 1)])
    for p, k in zip(d['parts'], ((0, 1), (0, 5), (5, 10), (10, 15))): p[1] = [Z[k]['trainer'], Z[k]['evaluator']]
    open(H + '/../parts/40_js_fs_data.js', 'w').write('// written by src/lesson6/fill.py from the recorded runs and rules68.py; do not edit by hand\nwindow.FSD=' + json.dumps(d, separators=(',', ':')) + ';\n')
