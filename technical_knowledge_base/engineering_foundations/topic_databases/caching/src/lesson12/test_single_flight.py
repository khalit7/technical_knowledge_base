"""What single_flight.py does when callers are cancelled or the load fails (part 'single flight tests' of l12.json)."""
import asyncio, logging, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from single_flight import SingleFlight
import store
buf = io.StringIO(); logging.basicConfig(stream=buf, level=logging.WARNING)


async def case(name, cancel=(), late=False, fail=False, n=5):
    f, asked = SingleFlight(), 0
    async def load(key):
        nonlocal asked; asked += 1; await asyncio.sleep(.05)
        if fail: raise ValueError('the database is away')
        return 'answer'
    T = [asyncio.create_task(f.get('k', load)) for _ in range(n)]; await asyncio.sleep(.01)
    for i in cancel: T[i].cancel()
    if late: await asyncio.sleep(.01); T.append(asyncio.create_task(f.get('k', load)))
    got = await asyncio.wait_for(asyncio.gather(*T, return_exceptions=True), 2); await asyncio.sleep(.06)
    return {'queries': asked, 'answers': [g if isinstance(g, str) else type(g).__name__ for g in got], 'left in running': len(f.running)}


async def main():
    out = {'nobody cancelled': await case(''), 'the first caller is cancelled': await case('', [0]), 'the first is cancelled, then another arrives': await case('', [0], late=True), 'a waiting caller is cancelled': await case('', [2]),
           'the load fails': await case('', fail=True), 'the load fails and every caller was cancelled': await case('', range(5), fail=True)}
    # the steps of the lesson's table: what running holds, and who still waits
    f, steps = SingleFlight(), []; go = asyncio.Event()
    async def load(key): await go.wait(); return 'answer'
    def note(*t): steps.append([list(f.running), [n for n, x in t if not x.done()]])
    a = asyncio.create_task(f.get('k', load)); note(); await asyncio.sleep(.01); note((1, a)); b = asyncio.create_task(f.get('k', load)); await asyncio.sleep(.01); note((1, a), (2, b))
    a.cancel(); await asyncio.sleep(.01); note((1, a), (2, b)); go.set(); await asyncio.sleep(.01); note((1, a), (2, b)); out['steps'] = steps; out['request 2 has'] = b.result()
    keep, asyncio.shield = asyncio.shield, lambda t: t; out['without shield, the first caller is cancelled'] = await case('', [0]); asyncio.shield = keep
    import gc; gc.collect(); await asyncio.sleep(.01); return out
r = asyncio.run(main()); r['messages in the log'] = [l.split(' coro')[0] for l in buf.getvalue().splitlines() if l.startswith(('ERROR', 'future', 'ValueError'))]; store.put({'single flight tests': r})
for k, v in r.items(): print(k, v)
