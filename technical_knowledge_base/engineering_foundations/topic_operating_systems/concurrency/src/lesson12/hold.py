# Section 7: Python's lock sleeps in the same futex call. Thread 1 holds the lock for half a second, thread 2 wants it.
import threading, time
lock = threading.Lock()
def one():
    with lock: time.sleep(0.5)
def two():
    with lock: pass
a = threading.Thread(target=one); b = threading.Thread(target=two); a.start(); time.sleep(0.1); b.start(); a.join(); b.join()
