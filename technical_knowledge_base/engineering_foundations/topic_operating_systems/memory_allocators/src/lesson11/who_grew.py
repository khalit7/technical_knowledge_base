import os, tracemalloc

answers = []

def one_round():
    answers.extend(os.urandom(1000) for i in range(5_000))

tracemalloc.start()
one_round()
before = tracemalloc.take_snapshot()
for n in range(10):
    one_round()
after = tracemalloc.take_snapshot()
print(after.compare_to(before, 'lineno')[0])
