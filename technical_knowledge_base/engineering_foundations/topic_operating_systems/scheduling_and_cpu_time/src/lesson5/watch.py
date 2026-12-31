"""Two endless loops and one program that mostly sleeps, all on one CPU, for 3 s; a watcher on another CPU reads their state every 2 ms. usage: watch.py CPU WATCHER_CPU"""
import os, signal, sys, time
cpu, other = map(int, sys.argv[1:3])
def start(kind):
    p = os.fork()
    if p: return p
    os.sched_setaffinity(0, {cpu})
    if kind == 'busy':
        while True: pass
    while True: time.sleep(0.005)
os.sched_setaffinity(0, {other}); P = {'trainer': start('busy'), 'evaluator': start('busy'), 'notebook': start('sleep')}; time.sleep(.3)
sched = lambda p: list(map(int, open(f'/proc/{p}/schedstat').read().split())); st = lambda p: open(f'/proc/{p}/stat').read().rsplit(')', 1)[1].split()[0]
ctx = lambda p: [int(l.split()[1]) for l in open(f'/proc/{p}/status') if 'ctxt' in l]
a = {n: (sched(p), ctx(p)) for n, p in P.items()}; t = time.perf_counter(); seen = {n: {} for n in P}; k = 0
while time.perf_counter() - t < 3:
    for n, p in P.items(): s = st(p); seen[n][s] = seen[n].get(s, 0) + 1
    k += 1; time.sleep(.002)
T = time.perf_counter() - t
for n, p in P.items():
    s, c = sched(p), ctx(p); run, wait = (s[0] - a[n][0][0]) / 1e9, (s[1] - a[n][0][1]) / 1e9
    print(f'{n:9} state {seen[n]} of {k} looks; in {T:.2f} s: ran {run:.3f} s, ready without a CPU {wait:.3f} s, asleep {T - run - wait:.3f} s; voluntary {c[0] - a[n][1][0]}, forced {c[1] - a[n][1][1]}')
for p in P.values(): os.kill(p, signal.SIGKILL); os.waitpid(p, 0)
