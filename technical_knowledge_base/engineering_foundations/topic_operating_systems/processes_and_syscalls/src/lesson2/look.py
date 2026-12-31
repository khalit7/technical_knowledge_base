import os
me = os.getpid()
for line in open(f"/proc/{me}/status"):
    if line.startswith(("Name", "State", "Pid", "PPid", "VmRSS")):
        print(line, end="")
print("open:", sorted(os.listdir(f"/proc/{me}/fd")))
