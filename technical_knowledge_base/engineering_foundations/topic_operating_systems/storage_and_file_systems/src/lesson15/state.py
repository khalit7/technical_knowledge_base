"""Starts order.py shuffled in the slow group and looks at its state every 10 ms."""
import os, subprocess, sys, time, collections
p = subprocess.Popen(['sh', '-c', 'echo $$ > /sys/fs/cgroup/slow/cgroup.procs; exec python3 -B order.py shuffled']); seen = collections.Counter(); time.sleep(.2); w = ''
while p.poll() is None:
    try: s = open(f'/proc/{p.pid}/stat').read().rsplit(')', 1)[1].split()[0]; w = open(f'/proc/{p.pid}/wchan').read() if s == 'D' else w
    except OSError: break
    seen[s] += 1; time.sleep(.01)
r = os.times(); print('states seen every 10 ms:', dict(seen), ' sleeps in', w, f' CPU time {r.children_user + r.children_system:.2f} s')
