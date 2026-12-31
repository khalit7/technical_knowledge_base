import os, signal, subprocess, time
import torch
A, b = torch.randn(8000, 8000), torch.randn(8000, 1)

def say(text):
    print(f"{time.time() - start:.1f} s: {text}", flush=True)

def tell(number, frame):
    say("the handler runs")

signal.signal(signal.SIGTERM, tell)
subprocess.Popen(["sh", "-c", f"sleep 0.5; kill {os.getpid()}"])
start = time.time()
say("one long calculation begins")
torch.linalg.solve(A, b)
say("the calculation is done")
