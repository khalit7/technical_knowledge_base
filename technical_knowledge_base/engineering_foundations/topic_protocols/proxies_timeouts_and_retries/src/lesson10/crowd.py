"""100 programs ask at the same moment; the service has room for 10 at a time and sends the others 503. They repeat after 1, 2, 4, 8 s, exactly or with chance.
usage (on the laptop): crowd.py <exact|half|full|library> <tries> <seed>   prints one line of JSON: served, tries, when each try left"""
import asyncio, json, random, sys, time
how, tries, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); rnd = random.Random(seed)
SPREAD = {'exact': lambda w: w, 'half': lambda w: rnd.uniform(w / 2, w), 'full': lambda w: rnd.uniform(0, w), 'library': lambda w: w * rnd.uniform(.75, 1)}[how]
B = b'{"question":"What colour is the sky?"}'; Q = b'POST /v1/messages HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n' % len(B) + B
async def one(t0, out):
    for i in range(tries):
        r, w = await asyncio.open_connection('203.0.113.10', 80); out.append([round(time.monotonic() - t0, 3), 0]); k = len(out) - 1; w.write(Q); status = int((await r.read())[9:12]); w.close(); out[k][1] = status
        if status == 200: return time.monotonic() - t0
        if i < tries - 1: await asyncio.sleep(SPREAD(2 ** i))
async def main():
    out, t0 = [], time.monotonic(); done = await asyncio.gather(*(one(t0, out) for _ in range(100))); ok = [d for d in done if d]
    print(json.dumps(dict(how=how, tries=tries, served=len(ok), questions=len(out), last=round(max(ok), 2), out=sorted(out))))
asyncio.run(main())
