"""Lesson 14: a WebSocket. The person presses Stop in the middle of a long answer, on the same connection."""
import base64, hashlib
from netw import *
CLIENT = r'''
import asyncio, json, time
from websockets.asyncio.client import connect
async def main():
    t0 = time.perf_counter(); ms = lambda: f'{(time.perf_counter() - t0) * 1000:6.0f} ms'
    async with connect('ws://chat.test/v1/live', compression=None) as ws:
        print(ms(), 'open'); await ws.send(json.dumps({'question': 'Tell me everything about the sky.'})); n = 0
        async for m in ws:
            m = json.loads(m); print(ms(), 'got', m); n += 1
            if n == 6: await ws.send(json.dumps({'stop': True})); print(ms(), 'sent stop')
            if 'stopped after' in m: break
asyncio.run(main())
'''
def frames(rows, frm):
    d = b''.join(r['payload'] for r in rows if r['frm'] == frm and r['data']); d = d[d.index(b'\r\n\r\n') + 4:]; out = []
    while len(d) >= 2:
        n, i, mask = d[1] & 127, 2, d[1] >> 7
        if n == 126: n, i = int.from_bytes(d[2:4], 'big'), 4
        key = d[i:i + 4] if mask else b''; i += len(key); p = d[i:i + n]; p = bytes(c ^ key[k % 4] for k, c in enumerate(p)) if mask else p
        out.append((d[:i].hex(' '), i, n, {1: 'text', 8: 'close', 9: 'ping', 10: 'pong'}.get(d[0] & 15), p.decode(errors='replace') if d[0] & 15 == 1 else p.hex(' '))); d = d[i + n:]
    return out
if __name__ == '__main__':
    head(14, 'a WebSocket, and Stop')
    with World('front', 'app', 'live') as w:
        w.model(gap_ms=50, pieces=[f' word{i}' for i in range(1, 41)]); cap = w.capture('laptop', filt='tcp port 80'); print(w.run('laptop', [PY, '-c', CLIENT])); rows = cap.stop()
        H = [r['payload'].decode().split('\r\n\r\n')[0] for r in rows if r['proto'] == 'HTTP'][:2]; print('\nthe request and the answer that change the protocol\n' + '\n\n'.join(H))
        k = next(l.split(': ')[1] for l in H[0].split('\r\n') if l.lower().startswith('sec-websocket-key')); print('\nworked out here from the key:', base64.b64encode(hashlib.sha1((k + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode())
        print('\nframes from the laptop (4 bytes of mask in each)'); [print(f'  head {h:<18} {i} + {n} bytes  {t}: {p}') for h, i, n, t, p in frames(rows, 'laptop')]
        F = frames(rows, 'front'); print('frames from the service, the first and the last two'); [print(f'  head {h:<18} {i} + {n} bytes  {t}: {p}') for h, i, n, t, p in F[:1] + F[-2:]]; print('pieces sent:', len(F) - 2, 'of 40;', w.log('live@app').strip().splitlines()[-1:] if 'live@app' in w.procs else w.log('live').strip().splitlines()[-1:])
