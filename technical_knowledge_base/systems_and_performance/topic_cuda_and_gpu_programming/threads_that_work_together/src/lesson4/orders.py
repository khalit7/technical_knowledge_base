"""The live box: all orders in which 4 threads can do their steps, for the four ways of adding up 3, 7, 12, 20. Writes out/orders.txt; check_lesson.mjs compares the box with it."""
import collections, functools, sys
LOSS, OLD = (3, 7, 12, 20), 60
def results(way):
    """{final sum: number of orders}"""
    # a state: where each thread is, the shared places, what each thread has read
    def start(): return ((0,) * 4, (0,) if way in ('plain', 'atomic') else (OLD,) * 4, (None,) * 4)
    LEN = {'plain': (2,) * 4, 'atomic': (1,) * 4}.get(way, (3, 2, 1, 1))              # shared memory: put; add s[t + 2] (threads 0 and 1); add s[1] (thread 0)
    @functools.lru_cache(None)
    def go(pos, mem, saw):
        if pos == LEN: return {mem[0]: 1}
        out = collections.Counter()
        for t in range(4):
            if pos[t] == LEN[t]: continue
            if way == 'barrier' and pos[t] == 1 and min(pos) < 1: continue             # first barrier: all four have put their number
            if way == 'barrier' and pos[t] == 2 and pos[1] < 2: continue               # second barrier: round 1 is over
            m, s = list(mem), list(saw)
            if way == 'plain':
                if pos[t] == 0: s[t] = m[0]
                else: m[0] = s[t] + LOSS[t]
            elif way == 'atomic': m[0] += LOSS[t]
            elif pos[t] == 0: m[t] = LOSS[t]
            else: m[t] += m[t + (2 if pos[t] == 1 else 1)]
            for k, v in go(tuple(p + (j == t) for j, p in enumerate(pos)), tuple(m), tuple(s)).items(): out[k] += v
        return out
    return go(*start())
for way in ('plain', 'atomic', 'nobarrier', 'barrier'):
    r = results(way); print(way, 'orders', sum(r.values()), 'right', r[42], 'smallest', min(r), 'largest', max(r), 'different', len(r))
