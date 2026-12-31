import os
a = os.open("rows.txt", os.O_RDONLY)
if os.fork() == 0:
    print("worker 0: number", a, "gives", os.read(a, 6), flush=True)
    os._exit(0)
os.wait()
print("trainer:  number", a, "gives", os.read(a, 6))
b = os.open("rows.txt", os.O_RDONLY)
print("trainer:  number", b, "gives", os.read(b, 6))
