import os, time
if os.fork() == 0:
    print("worker 0: my parent is", os.getppid(), flush=True)
    time.sleep(2)
    print("worker 0: my parent is", os.getppid(), flush=True)
    os._exit(0)
time.sleep(1)
print("trainer:  I am", os.getpid(), "and I end now", flush=True)
