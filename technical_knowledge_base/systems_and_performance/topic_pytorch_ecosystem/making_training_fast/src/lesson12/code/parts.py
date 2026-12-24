import statistics
import time
from job import backward, endless, forward, load, report, update
from timing import wait

batches = endless()
names = ["load", "forward", "backward", "update", "report"]
times = {name: [] for name in names}

for i in range(25):
    wait()
    clock = [time.perf_counter()]

    def read():                 # wait for the card, then read the clock
        wait()
        clock.append(time.perf_counter())

    x, y = load(batches)
    read()
    scores, loss = forward(x, y)
    read()
    backward(loss)
    read()
    update()
    read()
    report(scores, loss, y)
    read()
    if i >= 5:                  # the first 5 steps do not count
        for name, a, b in zip(names, clock, clock[1:]):
            times[name].append(1000 * (b - a))

for name in names:
    t = times[name]
    print(f"{name:9}{statistics.median(t):6.2f} ms, from {min(t):.2f} to {max(t):.2f}")
print(f"together {sum(statistics.median(t) for t in times.values()):6.2f} ms")
