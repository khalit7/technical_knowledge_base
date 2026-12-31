"""A deadlock without a lock of your own (WRONG on purpose): two threads, two queues with 2 places each. Each puts 3 things in before it takes one out."""
import queue, threading, time

work, results = queue.Queue(maxsize=2), queue.Queue(maxsize=2)

def side(out, into):
    for i in range(3): out.put(i)            # the third finds no place: sleeps
    for i in range(3): into.get()

a = threading.Thread(target=side, args=(work, results), daemon=True); b = threading.Thread(target=side, args=(results, work), daemon=True)
a.start(); b.start(); time.sleep(3)
print("both still there after 3 s:", a.is_alive() and b.is_alive(), " places full:", work.full() and results.full())
