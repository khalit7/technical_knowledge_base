"""Lesson 6: three busy programs on one CPU with nice 0, 5 and 10. The kernel turns these into the weights 1024, 335 and 110 (kernel/sched/core.c, sched_prio_to_weight).
RUN: box -c 1 -C 8 -- python3 s06_nice_shares.py"""
import multiprocessing as mp, os, time

NICE = {'trainer': (0, 1024), 'evaluator': (5, 335), 'notebook': (10, 110)}
SECONDS = 10


def program(name, nice, go, out):
    os.nice(nice); go.wait(); end = time.monotonic() + SECONDS; c0 = time.process_time()
    while time.monotonic() < end: pass
    forced = open('/proc/self/status').read().split('nonvoluntary_ctxt_switches:')[1].split()[0]
    out.put((name, time.process_time() - c0, int(forced)))


go, out = mp.Barrier(3), mp.Queue()
ps = [mp.Process(target=program, args=(n, k, go, out)) for n, (k, w) in NICE.items()]
for p in ps: p.start()
got = sorted((out.get() for _ in ps), key=lambda g: -g[1]); total = sum(g[1] for g in got)
for name, cpu, forced in got:
    k, w = NICE[name]
    print(f'{name:10} nice {k:2}  weight {w:4}: expected {100 * w / 1469:4.1f}%   got {cpu:.2f} s of {total:.2f} s = {100 * cpu / total:4.1f}%   forced switches {forced}')
