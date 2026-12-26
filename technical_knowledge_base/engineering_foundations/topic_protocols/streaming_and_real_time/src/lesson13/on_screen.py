"""Runs a program with a terminal as its output, as a person would, and prints [ms, text] for everything that appears there."""
import json, os, pty, sys, time
t0 = time.perf_counter(); pid, fd = pty.fork()
if not pid: os.execvp(sys.argv[1], sys.argv[1:])
while True:
    try: b = os.read(fd, 65536)
    except OSError: break
    if not b: break
    print(json.dumps([round((time.perf_counter() - t0) * 1000), b.decode()]))
os.waitpid(pid, 0)
