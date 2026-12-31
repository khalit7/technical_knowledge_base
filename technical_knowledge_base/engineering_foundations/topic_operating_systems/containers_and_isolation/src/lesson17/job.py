# job.py: the shape of our training job, without PyTorch: a trainer and two workers
import os, socket, time

name = "trainer "
for w in (0, 1):
    if os.fork() == 0:
        name = f"worker {w}"
        break
time.sleep(0.5)                      # let all three start
seen = [p for p in os.listdir("/proc") if p.isdigit()]
print(f"{name}: I am process {os.getpid()}, I see {len(seen)} processes, host name {socket.gethostname()}", flush=True)
time.sleep(600)                      # stands for the training
