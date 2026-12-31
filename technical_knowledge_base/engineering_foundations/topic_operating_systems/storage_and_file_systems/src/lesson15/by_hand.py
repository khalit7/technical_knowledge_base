"""Two rules of the text, played through: the kernel's read-ahead for data.bin in order and shuffled (mm/readahead.c: a miss with at least two cached pages before it counts as reading in order),
and five pages with room for four in every order."""
import itertools, random

def grow(s, m): return 4 * s if s < m // 16 else 2 * s if s <= m // 2 else m

def requests(order, n=2500, m=32, cut=2048):          # cut: where the second stretch of data.bin begins on the disk
    have, mark, count, prev = set(), set(), 0, -1; start = size = ahead = 0
    def order_group():
        nonlocal count
        run = False
        for p in range(start, min(start + size, n)):
            if p in have: run = False; continue
            count += not run or p == cut; run = True; have.add(p)
        if ahead and start + size - ahead < n: mark.add(start + size - ahead)
    for p in order:
        if p in have:
            if p in mark:
                mark.discard(p)
                if p == start + size - ahead: start += size; size = grow(size, m); ahead = size; order_group()
                else:
                    s = p + 1
                    while s in have and s - p <= m: s += 1
                    if s - p <= m: start = s; size = grow(s - p + 1, m); ahead = size; order_group()
        elif p == 0 or 0 <= p - prev <= 1: start, size, ahead = p, 4, 3; order_group()
        else:
            k = 0
            while k < m and p - 1 - k in have: k += 1
            if k <= 1: old = start, size, ahead; start, size, ahead = p, 1, 0; order_group(); start, size, ahead = old
            else: k *= 2 if p == k else 1; start, size, ahead = p, min(k + 1, m), 1; order_group()
        prev = p
    return count

def misses(order, hold=(1, 2, 3, 4)):                 # hold: the longest unused page first
    c, m = list(hold), 0
    for p in order:
        if p in c: c.remove(p)
        else: m += 1; c.pop(0)
        c.append(p)
    return m

shuffled = list(range(2500)); random.seed(1); random.shuffle(shuffled)
IN_ORDER, SHUFFLED = requests(range(2500)), requests(shuffled)
A = [misses(o) for o in itertools.permutations(range(5))]; ONE, MEAN = misses((3, 0, 1, 4, 2)), sum(A) / len(A)
if __name__ == '__main__': print('in order', IN_ORDER, 'shuffled', SHUFFLED, '; five pages, room for four: 3 0 1 4 2 needs', ONE, ', mean of', len(A), 'orders', round(MEAN, 2))
