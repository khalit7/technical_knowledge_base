"""Eviction (part 'evict' of l12.json): six requests by hand, the 17 requests with LRU and LFU, a full Redis with the default policy and with allkeys-lru, and XFetch simulated 5,000 times (part 'xfetch')."""
import collections, heapq, json, math, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from redis_own import Redis
import redis, store


def walk(seq, size, policy):
    held, uses, last, out = [], collections.Counter(), {}, []
    for t, k in enumerate(seq):
        hit = k in held; gone = None
        if not hit:
            if len(held) == size: gone = min(held, key=lambda x: (uses[x], last[x]) if policy == 'LFU' else last[x]); held.remove(gone); del uses[gone]
            held.append(k)
        uses[k] += 1; last[k] = t
        out.append({'ask': k, 'hit': hit, 'out': gone, 'held': sorted(held, key=lambda x: -last[x]), 'uses': {x: uses[x] for x in held}})
    return {'steps': out, 'hits': sum(s['hit'] for s in out)}


SHORT = ['Emma', 'Karim', 'Lucia', 'Emma', 'Oskar', 'Karim']; LONG = list('ABACBAACB') + ['s1', 's2', 's3', 's4'] + list('ABCA')
d = {'by hand': walk(SHORT, 3, 'LRU'), 'LRU': walk(LONG, 4, 'LRU'), 'LFU': walk(LONG, 4, 'LFU')}
for name, more in [('default policy', []), ('allkeys-lru', ['--maxmemory-policy', 'allkeys-lru'])]:
    with Redis(55612, '~/kb_data/db/lessons/l12/redis', '--maxmemory', '10mb', *more) as R:
        r = R.client(); ok = bad = 0; err = ''
        for i in range(100_000):
            try: r.set(f'chats:{i}', 'x' * 100, ex=300); ok += 1
            except redis.ResponseError as e: bad += 1; err = str(e)
        i = r.info(); d['full Redis, ' + name] = {'policy': i['maxmemory_policy'], 'maxmemory': i['maxmemory'], 'stored': ok, 'refused': bad, 'error': err, 'keys at the end': r.dbsize(), 'evicted': i['evicted_keys']}


def xfetch(g, rate=200, rebuild=.3, beta=1.0, life=60.0):
    """One expiry: requests at random times (rate a second); each decides alone. A copy written at 0 ends at `life`. Returns the queries until the first new copy is stored."""
    t, n, ready = life - 12 * rebuild, 0, math.inf
    while True:
        t += g.expovariate(rate)
        if t >= ready: return n
        if t - rebuild * beta * math.log(1 - g.random()) >= life: n += 1; ready = min(ready, t + rebuild)


g = random.Random(12); q = sorted(xfetch(g) for _ in range(5000))
x = {'expiries': 5000, 'mean': round(statistics.mean(q), 2), 'median': q[2500], 'exactly one': round(sum(v == 1 for v in q) / 5000, 3), 'at most 5': round(sum(v <= 5 for v in q) / 5000, 3), 'most': q[-1]}
store.put({'evict': d, 'xfetch': x}); print(json.dumps(d['by hand'])); print({k: v['hits'] for k, v in d.items() if 'hits' in v}, {k: v for k, v in d.items() if 'full' in k}, x)
