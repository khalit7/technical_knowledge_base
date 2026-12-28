"""Lesson 22, section 8: who is the slower side, the processor or the card? The middle of 21 rounds is printed."""
import re
from writer import *
model = trained(); window = start_window(); write = writer(model, window); [write() for _ in range(50)]
source = '''torch.cuda.synchronize()
a = time.perf_counter()
for _ in range(10):
    write()
b = time.perf_counter()                 # all orders are given
torch.cuda.synchronize()
c = time.perf_counter()                 # all work is done
# seconds for 10 characters: times 1e6 / 10 = 1e5 gives µs for one
print(f"orders {(b - a) * 1e5:.0f} µs, all {(c - a) * 1e5:.0f} µs per character")'''
rounds = []
for _ in range(21): exec(source, globals() | dict(print=rounds.append))
print(sorted(rounds, key=lambda s: int(re.findall(r'(\d+) µs', s)[1]))[10])
