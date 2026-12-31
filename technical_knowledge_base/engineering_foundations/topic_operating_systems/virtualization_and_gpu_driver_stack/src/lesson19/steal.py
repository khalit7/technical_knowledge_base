"""steal.py: in our virtual machine: small machines (one CPU each) that share ONE of our CPUs; each does the same work. What do they see?"""
import os, subprocess, sys, threading
env = dict(os.environ, LD_LIBRARY_PATH='/work/q/lib')
def start():
    p = subprocess.Popen(['taskset', '-c', '1', '/work/q/qemu-system-x86_64', '-L', '/work/q/share', '-enable-kvm', '-cpu', 'host', '-m', '256', '-smp', '1', '-display', 'none', '-nic', 'none', '-no-reboot', '-kernel', '/work/q/vmlinuz', '-initrd', '/tmp/small.cpio',
      '-append', 'console=ttyS0 quiet loglevel=3 rdinit=/init', '-serial', 'stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True, bufsize=1)
    until(p, 'ready'); return p
def until(p, s):
    out = []
    while True:
        l = p.stdout.readline(); out.append(l.strip())
        if not l or s in l: return out
def ask(p, t): p.stdin.write(t + '\n'); p.stdin.flush(); return until(p, 'done')
def one(p, name):
    a = ask(p, 'stat 0')[0].split()[1:]; w = ask(p, 'add 14000000000')[-1]; b = ask(p, 'stat 0')[0].split()[1:]
    d = [int(y) - int(x) for x, y in zip(a, b)]; print(f'{name}: {w}; hundredths of a second: user {d[0]} system {d[2]} idle {d[3]} steal {d[7]}', flush=True)
ms = [start() for _ in range(2)]
for r in range(3):
    print('alone'); one(ms[0], 'machine A')
    print('together'); T = [threading.Thread(target=one, args=(m, 'machine ' + n)) for m, n in zip(ms, 'AB')]; [t.start() for t in T]; [t.join() for t in T]
for m in ms: ask(m, 'nothing 0'); m.stdin.write('off 0\n'); m.stdin.flush(); m.wait()
