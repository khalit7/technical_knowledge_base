import threading

line = "1"          # what each line of the log says: one step
steps = 0           # one counter for both threads

def add():
    global steps
    for i in range(1_000_000):
        steps += int(line)

thread_1 = threading.Thread(target=add)
thread_2 = threading.Thread(target=add)
thread_1.start()
thread_2.start()
thread_1.join()
thread_2.join()
print(f"{steps:,}")
