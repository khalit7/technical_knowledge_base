"""Lesson 21, broken job 1: "the CPUs look free, but the job is slow." WRONG on purpose: 16 threads under a limit of 2 CPUs.
Cause in part 2. The file that tells: /sys/fs/cgroup/cpu.stat (nr_throttled). Cure: as many threads as the limit allows.
RUN: box -c 2 -- python3 b1_slow.py"""
import subprocess, sys

JOB = '''
import sys, time, torch
if len(sys.argv) > 1: torch.set_num_threads(int(sys.argv[1]))
x = torch.randn(1500, 1500); t = time.time()
for step in range(1, 61):
    x @ x
    if step % 30 == 0: print(f"step {step}, {time.time() - t:.1f} s", flush=True)
'''
stat = lambda: {k: int(v) for k, v in (l.split() for l in open('/sys/fs/cgroup/cpu.stat'))}
for name, args in (('as the user started it', []), ('cured: torch.set_num_threads(2)', ['2'])):
    print('--', name, flush=True); a = stat(); subprocess.run([sys.executable, '-c', JOB, *args], check=True); b = stat()
    print(f"   cpu.stat: stopped in {b['nr_throttled'] - a['nr_throttled']} of {b['nr_periods'] - a['nr_periods']} periods; CPU time {(b['usage_usec'] - a['usage_usec']) / 1e6:.1f} s", flush=True)
