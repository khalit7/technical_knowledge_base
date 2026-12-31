"""Lesson 2: a zombie (ended, but nobody asked for its exit code) and an orphan (its parent ended first).
RUN: box -- sh -c 'python3 s02_zombie_orphan.py; true'"""
import os, time


def state(pid):
    try: lines = dict(l.split(':', 1) for l in open(f'/proc/{pid}/status').read().splitlines())
    except FileNotFoundError: return f'process {pid} is gone'
    return f"process {pid}: state {lines['State'].strip()}, parent {lines['PPid'].strip()}, memory {lines.get('VmRSS', ' none').strip()}"


child = os.fork()
if child == 0: os._exit(7)
time.sleep(0.2)
print('worker 0 has ended, the trainer has not asked:', state(child))
print('kill it?'); os.kill(child, 9); time.sleep(0.1); print('  still there:', state(child))
print('the trainer asks:', os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), '->', state(child))

r, w = os.pipe()
middle = os.fork()
if middle == 0:
    grandchild = os.fork()
    if grandchild == 0: time.sleep(1); os._exit(0)
    os.write(w, str(grandchild).encode()); time.sleep(0.3); os._exit(0)
g = int(os.read(r, 20))
print('\nworker 1 has a helper:           ', state(g))
os.waitpid(middle, 0)
print('worker 1 has ended, the helper not:', state(g))
