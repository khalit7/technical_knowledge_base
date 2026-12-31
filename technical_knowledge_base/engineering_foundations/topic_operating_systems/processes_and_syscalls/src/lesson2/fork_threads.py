"""How many threads does a forked worker have, if the trainer has two?"""
import os, threading, time, warnings
warnings.simplefilter("ignore")
threads = lambda: [l.split()[1] for l in open("/proc/self/status") if l.startswith("Threads")][0]
threading.Thread(target=time.sleep, args=(1,)).start()
print("trainer: threads", threads(), flush=True)
if os.fork() == 0:
    print("worker 0: threads", threads(), flush=True)
    os._exit(0)
os.wait()
