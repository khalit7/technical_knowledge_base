"""One place, one loader, two consumers, and ONE condition variable for "full" and "empty" (WRONG on purpose with notify; right with notify_all)."""
import sys, threading

queue = []
changed = threading.Condition()
tell = changed.notify_all if len(sys.argv) > 1 else changed.notify
N, got = 20_000, []

def consumer():
    while True:
        with changed:
            while not queue: changed.wait()
            got.append(queue.pop(0)); tell()

def loader():
    for i in range(N):
        with changed:
            while queue: changed.wait()
            queue.append(i); tell()

for f in (consumer, consumer, loader): threading.Thread(target=f, daemon=True).start()
before = -1
while len(got) < N and len(got) != before:
    before = len(got); threading.Event().wait(2)
print(f"all {N:,} batches taken" if len(got) == N else f"stands still after {len(got):,} of {N:,} batches; in the queue: {len(queue)}; asleep: {len(changed._waiters)}")
