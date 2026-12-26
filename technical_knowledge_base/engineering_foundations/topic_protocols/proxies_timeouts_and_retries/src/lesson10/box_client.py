"""Many settings of the live box at once, at a tenth of the time. stdin: a list of settings; stdout: what each program saw. A program's own limit is one of silence, as in httpx."""
import asyncio, json, sys, time
async def one(c, gate):
    async with gate:
        b = json.dumps(dict(question='Why?', stream=c['send'] != 'whole', lab=dict(model_limit=c['app'] / 10, signs=1.5 if c['send'] == 'signs' else None, careful=True,
            model=dict(first_ms=c['think'] * 100, gap_ms=100, pieces=['x '] * (c['write'] + 1))))).encode()
        r, w = await asyncio.open_connection('203.0.113.10', 80); w.write(b'POST /v1/messages HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n' % len(b) + b)
        t, got, end = time.monotonic(), b'', 'closed'
        while True:
            try: d = await asyncio.wait_for(r.read(65536), c['program'] / 10)
            except asyncio.TimeoutError: end = 'my limit'; break
            except ConnectionResetError: end = 'reset'; break
            if not d: break
            got += d
        ms = time.monotonic() - t; w.close(); return dict(c, status=int(got[9:12]) if got else 0, s=round(ms * 10, 1), end=end, json=b'"error"' in got, html=b'<html>' in got, error=b'event: error' in got, done=b'event: done' in got or b'"answer"' in got, words=got.count(b'"text"'))
async def main():
    gate = asyncio.Semaphore(48); print(json.dumps(await asyncio.gather(*(one(c, gate) for c in json.load(sys.stdin)))))
asyncio.run(main())
