"""A trainer calculates with many threads, then forks a worker that calculates too. Does the worker finish? With an argument, the worker first asks for one thread, as DataLoader's workers do."""
import os, sys, time, torch
a = torch.randn(2000, 2000); a @ a
n = open("/proc/self/status").read().split("Threads:")[1].split()[0]
p = os.fork()
if p == 0:
    if len(sys.argv) > 1: torch.set_num_threads(1)
    a @ a; os._exit(0)
for i in range(100):
    if os.waitpid(p, os.WNOHANG)[0]: print("trainer had", n, "threads; worker finished"); break
    time.sleep(.05)
else:
    s = open(f"/proc/{p}/status").read().split("State:")[1].split()[0]; print("trainer had", n, "threads; worker not finished after 5 s, state", s); os.kill(p, 9); os.wait()
