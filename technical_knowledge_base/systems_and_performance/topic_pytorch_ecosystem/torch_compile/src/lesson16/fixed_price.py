"""Section 4, on the CPU: 4 numbers, 1 to 18 small operations, eager and compiled; and a function that does nothing, compiled (guards and the way in). Microseconds a call: the median of 9 rounds of 20,000 calls. Prints JSON."""
import json, statistics as S, time, torch
torch.set_num_threads(4); x = torch.tensor([1., 2., 3., 4.])
def one(x): return x * 3
def three(x): return (x * 3 + 1) / 2
def six(x): return ((x * 3 + 1) / 2 * 3 + 1) / 2
def eighteen(x):
    for _ in range(6): x = (x * 3 + 1) / 2
    return x
def nothing(x): return x
def us(f):
    f(x); f(x); r = []
    for _ in range(9):
        a = time.perf_counter()
        for _ in range(20000): f(x)
        r.append((time.perf_counter() - a) / 20000 * 1e6)
    return round(S.median(r), 2)
O = {n: [us(f), us(torch.compile(f))] for n, f in (('1', one), ('3', three), ('6', six), ('18', eighteen))}
O['nothing, compiled'] = us(torch.compile(nothing, backend='eager')); print(json.dumps(O))
