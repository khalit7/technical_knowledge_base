"""The chat service's WebSocket, /v1/live, port 8001 behind nginx: the person's side sends {"question": ..} or {"stop": true} at any time, the service sends word pieces."""
import asyncio, json, http.client
import websockets
from websockets.asyncio.server import serve


async def talk(ws):
    task = None
    async def answer(q):
        loop, n = asyncio.get_running_loop(), 0
        c = http.client.HTTPConnection('10.0.0.12', 9000)
        try:
            await loop.run_in_executor(None, lambda: c.request('POST', '/generate', json.dumps({'question': q}))); r = await loop.run_in_executor(None, c.getresponse)
            while 'piece' in (m := json.loads(await loop.run_in_executor(None, r.readline) or b'{}')): n += 1; await ws.send(json.dumps({'text': m['piece']}))
            await ws.send(json.dumps({'done': n}))
        except asyncio.CancelledError: c.sock and c.sock.close(); c.close(); await ws.send(json.dumps({'stopped after': n})); print('stopped after', n, flush=True)
    async for m in ws:
        m = json.loads(m)
        if 'question' in m: task = asyncio.create_task(answer(m['question']))
        elif m.get('stop') and task: task.cancel()


async def main():
    async with serve(talk, '0.0.0.0', 8001, compression=None) as s: await s.serve_forever()
if __name__ == '__main__': asyncio.run(main())
