"""Lesson 7: the same work under a limit of 2 CPUs, with 2 threads and with 16. The kernel counts the periods in which the group was stopped.
RUN: box -c 2 -C 8-23 -- python3 s07_limit.py"""
import subprocess, sys

WORK = '''
import sys, time, torch
torch.set_num_threads(int(sys.argv[1]))
def stat(): return {k: int(v) for k, v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
x = torch.randn(1500, 1500); x @ x
a, t, took = stat(), time.perf_counter(), []
for _ in range(100):
    u = time.perf_counter(); x @ x; took.append(1000 * (time.perf_counter() - u))
b = stat(); d = {k: b[k] - a[k] for k in a}; took.sort()
print(f"{sys.argv[1]:>2} threads: periods {d['nr_periods']:3}, stopped in {d['nr_throttled']:3}, waiting time added up over the CPUs {d['throttled_usec'] / 1e6:5.2f} s, CPU time {d['usage_usec'] / 1e6:.2f} s; rough: all {time.perf_counter() - t:.2f} s, one product: middle {took[50]:.0f} ms, slowest {took[-1]:.0f} ms")
'''
print('100 matrix products (1500 x 1500) under a limit of 2 CPUs', flush=True)
for threads in ('2', '4', '16'): subprocess.run([sys.executable, '-c', WORK, threads], check=True)
