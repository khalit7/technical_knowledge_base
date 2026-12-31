import threading

line = "1"
steps = 0
lock = threading.Lock()

def add():
    global steps
    own = 0
    for i in range(1_000_000):
        own += int(line)
    with lock:
        steps += own

thread_1 = threading.Thread(target=add)
thread_2 = threading.Thread(target=add)
thread_1.start()
thread_2.start()
thread_1.join()
thread_2.join()
print(f"{steps:,}")
