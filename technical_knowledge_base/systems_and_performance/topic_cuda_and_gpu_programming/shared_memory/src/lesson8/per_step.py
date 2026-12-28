"""Machine code on standard input (cuobjdump -sass of one kernel). The loop with the most multiply-adds between a jump back and its target: its instructions by kind, for 16 steps of k."""
import re, sys, collections
L = [(int(a, 16), o) for a, o in re.findall(r'^\s+/\*([0-9a-f]{4})\*/\s+(.*?)\s*;', sys.stdin.read(), re.M)]; best = None
for i, (a, o) in enumerate(L):
    m = re.search(r'\bBRA\S* .*?0x([0-9a-f]+)', o)
    if m and int(m[1], 16) < a:
        body = [x for b, x in L if int(m[1], 16) <= b <= a]; n = sum('FFMA' in x for x in body)
        if n and (best is None or n > best[0]): best = n, body
n, body = best
def kind(x):
    op = re.sub(r'^@\S+ ', '', x).split()[0]
    for k, p in (('multiply and add', 'FFMA'), ('request to the caches', 'LDG'), ('read of shared memory, four numbers', 'LDS.128'), ('read of shared memory, one number', 'LDS'), ('write to shared memory', 'STS'), ('barrier', 'BAR'), ('address with a whole row added', 'IMAD.WIDE')):
        if op.startswith(p): return k
    return 'loop and other addresses'
c = collections.Counter(map(kind, body)); print(f'the loop does {n} steps of k in {len(body)} instructions')
for k, v in sorted(c.items()): print(f'{k} | {v * 16 / n:g}')
print(f'all | {len(body) * 16 / n:g}')
