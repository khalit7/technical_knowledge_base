import os, threading

steps = 0

def add():
    global steps
    steps += 1
    print("inside:", steps)

print("a thread")
t = threading.Thread(target=add)
t.start()
t.join()
print("after it:", steps)

print("a process")
if os.fork() == 0:
    add()
    os._exit(0)
os.wait()
print("after it:", steps)
