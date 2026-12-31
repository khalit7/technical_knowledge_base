"""How long after the signal does Python's handler run? python3 late.py loop|sleep|call [repeats]. Prints per repeat: delay of the handler, and what was left of the work when the signal came (ms)."""
import os, signal, subprocess, sys, time
import torch
torch.set_num_threads(2)
A, b = torch.randn(5000, 5000), torch.randn(5000, 1)
ran = None

def note_the_time(number, frame):
    global ran
    ran = time.time()

def python_loop():
    x = 0
    for i in range(20_000_000): x += i

signal.signal(signal.SIGTERM, note_the_time)
work = {'loop': python_loop, 'sleep': lambda: time.sleep(0.8), 'call': lambda: torch.linalg.solve(A, b)}[sys.argv[1]]
work()                               # once to warm up
for _ in range(int(sys.argv[2])):
    ran = None
    # the sender: an own process that notes the time and sends
    s = subprocess.Popen([sys.executable, '-c', f'import os, time; time.sleep(0.2); t = time.time(); os.kill({os.getpid()}, 15); print(t)'], stdout=subprocess.PIPE, text=True)
    work(); end = time.time(); time.sleep(0.01)
    sent = float(s.communicate()[0])
    if sent < end: print(sys.argv[1], round((ran - sent) * 1000, 2), round((end - sent) * 1000, 1), flush=True)
