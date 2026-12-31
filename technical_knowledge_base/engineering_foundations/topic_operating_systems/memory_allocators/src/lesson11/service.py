import collections, ctypes, os, sys, tracemalloc

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

kind = sys.argv[1]
answers, cache = [], {}
notes = collections.deque(maxlen=2_000)       # holds the last 2,000

def one_round(n):
    if kind == 'leak':                        # 5,000 answers, never let go
        answers.extend(os.urandom(1000) for i in range(5_000))
    if kind == 'cache':                       # room for 50,000 answers
        for i in range(5_000):
            cache[(n * 5_000 + i) % 50_000] = os.urandom(1000)
    if kind == 'holes':                       # round 15 is a very large one
        size = 200_000 if n == 15 else 5_000
        texts = [os.urandom(1000) for i in range(size)]
        notes.extend(texts[::100])            # a few stay for a while

tracemalloc.start()
start = resident()
for n in range(1, 41):
    one_round(n)
    if n in (5, 10, 20, 30, 40):
        live = tracemalloc.get_traced_memory()[0] / 1e6
        print(f'{kind:5} round {n:2}: {resident() - start:4.0f} MB in frames, '
              f'{live:4.0f} MB alive in Python')
ctypes.CDLL(None).malloc_trim(0)
print(f'{kind:5} after malloc_trim: {resident() - start:4.0f} MB in frames')
