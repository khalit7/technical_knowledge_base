"""Lesson 13: the prefetch queue. A loader thread puts batches in, the trainer takes them out; whoever cannot go on sleeps on a condition variable.
RUN: box -- python3 s13_queue.py"""
import collections, threading, time

queue, PLACES = collections.deque(), 2
changed = threading.Condition()                          # a lock, and a place to sleep until somebody says "something changed"
slept = {'loader': 0, 'trainer': 0}


def put(batch):
    with changed:                                        # take the lock
        while len(queue) == PLACES:                      # while, not if: after waking, look again
            slept['loader'] += 1; changed.wait()         # gives the lock back, sleeps, takes it again
        queue.append(batch); changed.notify()


def take():
    with changed:
        while not queue:
            slept['trainer'] += 1; changed.wait()
        batch = queue.popleft(); changed.notify(); return batch


def loader():
    for i in range(7): time.sleep(0.03); put(i)          # 30 ms to make a batch


c0 = time.process_time(); threading.Thread(target=loader).start(); got = []
for _ in range(7): got.append(take()); time.sleep(0.07)  # 70 ms to use one
print('taken in order:', got, '; slept: loader', slept['loader'], 'times, trainer', slept['trainer'], f'; CPU time of all of it {1000 * (time.process_time() - c0):.1f} ms')

looks, end = 0, time.perf_counter() + 0.5                # the same wait without a condition variable: ask again and again
c0 = time.process_time()
while time.perf_counter() < end: looks += 1; bool(queue)
print(f'asking in a loop for 0.5 s: {looks:,} looks, CPU time {1000 * (time.process_time() - c0):.0f} ms')
