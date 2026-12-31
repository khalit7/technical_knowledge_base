"""One CPU under the rules of Linux 6.8 (kernel/sched/fair.c: update_curr 1156, avg_vruntime 660, vruntime_eligible 727, pick_eevdf 878, update_deadline 978, place_entity 5158,
update_entity_lag 699, check_preempt_wakeup_fair 8268), with this PC's slice of 2.8 ms and a look at every tick of 1 ms. Exact fractions, times in ms.
run(programs, until) -> (programs, picks, books): books are (time, what the last program is owed) for the figure of section 7.   python3 rules68.py prints the comparison with the counted runs."""
from fractions import Fraction as F
W = {0: 1024, 5: 335, 10: 110}
def run(ts, until, size=F(28, 10), tick=F(1), new=1):   # new=2: programs that have just been started get half a slice first (PLACE_DEADLINE_INITIAL)
    for t in ts: t.update(w=W[t['nice']], v=F(0), d=F(0), lag=F(0), on='work' not in t, cpu=F(0), forced=0, left=t.get('work'), wake=t.get('sleep'), waits=[], due=None, log=[])
    for t in ts:
        if t['on']: t['d'] = size * 1024 / t['w'] / new
    V = lambda: (lambda q: sum(x['w'] * x['v'] for x in q) / sum(x['w'] for x in q))([x for x in ts if x['on']])
    now, cur, held, picks, books, nt, last = F(0), None, None, [], [], tick, ts[-1]
    def pick():
        q = [x for x in ts if x['on']]; v = V()
        if cur and cur['on'] and cur['v'] <= v and held == cur['d']: return cur           # the running one keeps the CPU while it is owed time and its slice lasts
        return min((x for x in q if x['v'] <= v), key=lambda x: (x['d'], x is cur))
    def switch():
        nonlocal cur, held
        n = pick()
        if n is not cur:
            if cur and cur['on']: cur['forced'] += 1
            if n['due'] is not None: n['waits'].append(now - n['due']); n['due'] = None
            picks.append((now, n['name']))
        cur = n; held = n['d']
    switch()
    while now < until:
        ev = [nt] + [x['wake'] for x in ts if not x['on']] + ([now + cur['left']] if 'work' in cur else [])
        t = min(ev); dt = t - now; now = t; again = False
        cur['cpu'] += dt; cur['v'] += dt * 1024 / cur['w']
        if 'work' in cur: cur['left'] -= dt
        if cur['v'] >= cur['d']: cur['d'] = cur['v'] + size * 1024 / cur['w']; again = True
        gone = None
        if 'work' in cur and cur['left'] <= 0:
            most = max(2 * size, tick) * 1024 / cur['w']; cur['lag'] = max(-most, min(most, V() - cur['v'])); cur['on'] = False; cur['wake'] = now + cur['sleep']; cur['left'] = cur['work']; again = True; gone = cur
        for x in ts:
            if not x['on'] and x['wake'] <= now and x is not gone:
                load = sum(y['w'] for y in ts if y['on']); x['v'] = V() - x['lag'] * (load + x['w']) / load
                x['d'] = x['v'] + size * 1024 / x['w']; x['on'] = True; x['due'] = now
                first = pick() is x; again = again or first
                x['log'].append((float(now), {y['name']: float(y['w'] * (V() - y['v']) / 1024) for y in ts if y['on']}, cur['name'], first))   # at each wake-up: what everybody is owed, who was running, does the woken one take the CPU
        if now == nt: nt += tick
        if again: switch()
        books.append((float(now), float(V() - last['v'] if last['on'] else last['lag']), last['on'], cur is last))
    return ts, picks, books
B = lambda *n: [dict(name=f'{i + 1}', nice=k) for i, k in enumerate(n)]
def sleeper(work, until=5000, pause=F(5)): return run([dict(name='trainer', nice=0), dict(name='evaluator', nice=0), dict(name='notebook', nice=0, work=F(work), sleep=pause + F(1, 77))], until)
if __name__ == '__main__':
    for n in ((0, 0), (0, 5), (0, 0, 5), (0,) * 8):
        ts, _, _ = run(B(*n), 6000); print('nice', *n, ':', ', '.join(f"{float(x['cpu']) / 1000:.2f} s, switched out {x['forced']} times" for x in ts))
    for w in ('0.02', '0.4', '1', '1.5'):
        ts, _, _ = sleeper(w); z = ts[2]['waits']; print(f'{w} ms of work after each sleep of 5 ms: {100 * sum(x < F(1, 10) for x in z) / len(z):.0f}% of the wake-ups at once, longest wait {float(max(z)):.1f} ms, {float(ts[2]["cpu"]) / 50:.1f}% of the CPU')
