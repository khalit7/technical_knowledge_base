import sys, threading, time

slots = threading.Semaphore(int(sys.argv[1]))
lock = threading.Lock()
now = most = 0

def fetch():
    global now, most
    with slots:                      # one down; at 0: sleep
        with lock:
            now += 1
            most = max(most, now)
        time.sleep(1)                # one file from the network
        with lock:
            now -= 1

start = time.time()
threads = [threading.Thread(target=fetch) for i in range(6)]
for t in threads: t.start()
for t in threads: t.join()
print(f"at most {most} at a time, done after {time.time() - start:.1f} s")
