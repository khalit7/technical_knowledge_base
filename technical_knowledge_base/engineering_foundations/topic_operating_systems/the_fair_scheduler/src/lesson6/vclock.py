"""Trainer (nice 0) and evaluator (nice 5) compute on one CPU for 5 s; the kernel's own books are read from /proc/PID/sched at the start and at the end. usage: vclock.py CPU"""
import os, signal, sys, time
os.sched_setaffinity(0, {int(sys.argv[1])}); kids = {}
for name, nice in (('trainer', 0), ('evaluator', 5)):
    p = os.fork()
    if p == 0:
        os.nice(nice)
        while True: pass
    kids[name] = p
def books(p):
    d = dict(l.split(':', 1) for l in open(f'/proc/{p}/sched') if ':' in l); d = {k.strip(): x.strip() for k, x in d.items()}
    return [float(d['se.sum_exec_runtime']), float(d['se.vruntime']), int(d['se.load.weight']), d.get('se.slice')]
time.sleep(1); a = {n: books(p) for n, p in kids.items()}; time.sleep(5); b = {n: books(p) for n, p in kids.items()}
for n, p in kids.items():
    c, v = b[n][0] - a[n][0], b[n][1] - a[n][1]; print(f'{n:9} weight {b[n][2] / 1024:.0f}  CPU time +{c:.1f} ms  virtual runtime +{v:.1f} ms  slice {b[n][3]}'); os.kill(p, signal.SIGKILL); os.wait()
