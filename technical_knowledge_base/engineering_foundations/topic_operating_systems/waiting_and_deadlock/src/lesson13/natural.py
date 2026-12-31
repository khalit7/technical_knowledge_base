"""The two-step wait of lost.py without a widened gap: how often is the wake-up lost in 5,000 rounds?"""
import threading

lost = 0
for i in range(5000):
    queue, lock, bell = [], threading.Lock(), threading.Condition()
    def loader():
        sum(range(2000))
        with lock: queue.append(i)
        with bell: bell.notify()
    t = threading.Thread(target=loader); t.start()
    with lock: empty = not queue
    if empty:
        with bell: lost += not bell.wait(timeout=0.2)
    t.join()
print(f"lost: {lost} of 5000")
