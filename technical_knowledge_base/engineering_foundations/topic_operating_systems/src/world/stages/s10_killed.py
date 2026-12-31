"""Lesson 10: a job that needs more than its container may have. What does its parent see, and what stays visible afterwards?
RUN: box -m 300m -- python3 s10_killed.py"""
import signal, subprocess, sys

read = lambda f: open('/sys/fs/cgroup/' + f).read()
events = lambda: dict(l.split() for l in read('memory.events').splitlines())
JOB = '''
import numpy as np
kept = []
while True:
    kept.append(np.ones(50_000_000, dtype=np.uint8))
    print(f'{len(kept) * 50} MB', end=' ', flush=True)
'''
print('limit:', f"{int(read('memory.max')):,} bytes; killed so far:", events()['oom_kill'], flush=True)
job = subprocess.run([sys.executable, '-c', JOB], capture_output=True, text=True)
print('the job printed:', job.stdout); print('error text:', repr(job.stderr))
print(f'exit code: {job.returncode} = signal {signal.Signals(-job.returncode).name}; a shell says {128 - job.returncode}')
e = events(); print('memory.events:', {k: e[k] for k in ('max', 'oom', 'oom_kill')})
print('memory now:', f"{int(read('memory.current')) / 1e6:.0f} MB, at its highest {int(read('memory.peak')) / 1e6:.0f} MB")
