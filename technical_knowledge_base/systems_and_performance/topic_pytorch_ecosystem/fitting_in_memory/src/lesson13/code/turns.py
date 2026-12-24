from statistics import median
from timing import time_ms

def in_turns(prepare, ways, rounds=5):   # every way once in each round
    ms = {way: [] for way in ways}
    for _ in range(rounds):
        for way in ways:
            run = prepare(way)
            run()
            ms[way].append(time_ms(run)[0])
    return {way: (median(t), min(t), max(t)) for way, t in ms.items()}
