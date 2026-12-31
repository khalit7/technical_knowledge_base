import os, time
worker = os.fork()
if worker == 0:
    os._exit(3)
time.sleep(1)
os.system(f"ps -o pid,ppid,stat,comm {worker}")
who, status = os.wait()
print("process", who, "ended with", os.waitstatus_to_exitcode(status))
os.system(f"ps -o pid,ppid,stat,comm {worker}")
