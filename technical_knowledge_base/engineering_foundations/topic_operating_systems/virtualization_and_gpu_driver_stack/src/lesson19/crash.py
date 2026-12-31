"""crash.py: on the PC: starts the virtual machine; from its first line on, counts the seconds, while the kernel in the machine is made to crash after 3 s."""
import os, subprocess, sys, threading, time
g = subprocess.Popen([os.path.expanduser('~/kb_data/os/lab/guest'), '-t', '30', '-d', sys.argv[1], '--', 'uname -r; sleep 3; echo c > /proc/sysrq-trigger'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
t0 = None; up = threading.Event()
def listen():
    global t0
    for l in g.stdout:
        t0 = t0 or time.time(); up.set(); print(f'{time.time()-t0:4.1f} s  guest | {l.rstrip()}', flush=True)
    r = g.wait(); print(f'{time.time()-t0:4.1f} s  the virtual machine has ended, exit code {r}', flush=True)
T = threading.Thread(target=listen); T.start(); up.wait()
for n in range(1, 7): print(f'{time.time()-t0:4.1f} s  PC    | {n}', flush=True); time.sleep(1)
T.join(); print('kernel of the PC:', os.uname().release)
