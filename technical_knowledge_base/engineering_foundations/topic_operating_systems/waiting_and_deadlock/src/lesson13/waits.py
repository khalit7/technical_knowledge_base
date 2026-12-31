"""What does the kernel say about a sleeping program? Five small programs, each waiting for something else."""
import os, subprocess, sys, time
W = [("a lock", "import threading; a = threading.Lock(); a.acquire(); a.acquire()"), ("a pipe", "import os; r, w = os.pipe(); os.read(r, 1)"), ("a child", "import subprocess; subprocess.run(['sleep', '9'])"),
     ("the clock", "import time; time.sleep(9)"), ("a connection", "import socket; s = socket.create_server(('127.0.0.1', 0)); c = socket.create_connection(s.getsockname()); c.recv(1)"), ("nothing: it computes", "while True: pass")]
for name, code in W:
    p = subprocess.Popen([sys.executable, "-c", code]); time.sleep(0.7)
    print(f"{name:22} state {open(f'/proc/{p.pid}/stat').read().rsplit(')', 1)[1].split()[0]}   {open(f'/proc/{p.pid}/wchan').read()}", flush=True); p.kill(); p.wait()
