"""N busy programs for 3 s that may use the CPUs given: CPU time of each and how often the kernel moved it. usage: moves.py N CPU,CPU,..."""
import os, sys, time
n, cpus = int(sys.argv[1]), set(map(int, sys.argv[2].split(','))); go = time.monotonic() + .3; os.sched_setaffinity(0, cpus)
mig = lambda: int(next(l for l in open('/proc/self/sched') if 'nr_migrations' in l).split(':')[1])
for i in range(n):
    if os.fork() == 0:
        time.sleep(go - time.monotonic()); c, m = time.process_time(), mig()
        while time.monotonic() < go + 3: pass
        print(f'  busy program {i + 1}: {time.process_time() - c:.2f} s of CPU time in 3 s, moved {mig() - m} times', flush=True); os._exit(0)
for i in range(n): os.wait()
