import subprocess, time
subprocess.run(["sh", "-c", "sleep 1 &"])
time.sleep(2)
subprocess.run(["ps", "-eo", "pid,ppid,stat,comm"])
