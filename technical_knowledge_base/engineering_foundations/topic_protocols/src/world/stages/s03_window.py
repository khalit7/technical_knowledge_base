"""Lesson 3: 100,000 bytes counted in packets and trips; then 5 MB on a line of 50 Mbit/s with a small and with a large window."""
from netw import *
from by_hand import file_100k, window
SEND = r'''
import socket, sys
s = socket.create_server(('0.0.0.0', 7000), backlog=4)
while True:
    c, _ = s.accept(); n = int(c.recv(20)); c.sendall(b'x' * n); c.close()
'''
GET = r'''
import json, socket, sys, time
n, box = int(sys.argv[1]), int(sys.argv[2]); s = socket.socket()
if box: s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 60000); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_WINDOW_CLAMP, box)          # the laptop never offers more room than this
s.connect(('203.0.113.10', 7000))
if box: s.setsockopt(socket.IPPROTO_TCP, socket.TCP_WINDOW_CLAMP, box)
t0 = time.perf_counter(); s.sendall(str(n).encode()); got = 0
while True:
    b = s.recv(1 << 20)
    if not b: break
    got += len(b)
print(json.dumps([got, round((time.perf_counter() - t0) * 1000)]))
'''
def get(w, n, box=0):
    o = w.run('laptop', [PY, '-c', GET, str(n), str(box)]); assert not o.code, o; return json.loads(o.out)
def rounds(rows):
    """data packets grouped by the trip in which they arrive"""
    D = [r for r in rows if r['frm'] == 'front' and r['data']]; out, last = [], None
    for r in D:
        if last is None or r['t'] - last > 30: out.append([r['t'], 0, 0])
        out[-1][1] += 1; out[-1][2] += r['data']; last = r['t']
    return out
if __name__ == '__main__':
    head(3, 'windows and trips')
    with World('front') as w:
        w.spawn('front', [PY, '-c', SEND]); w.wait('front', 7000)
        H = file_100k(); cap = w.capture('laptop'); got, ms = get(w, H['size']); rows = cap.stop(); R = rounds(rows)
        print(f'100,000 bytes: {sum(r[1] for r in R)} packets with data, by hand {H["packets"]}; after the request it took {ms} ms, by hand {H["ms"]}')
        for i, (t, n, b) in enumerate(R): print(f'  trip {i + 1}: {n:>3} packets, {b:>6} bytes, from {t:6.1f} ms    by hand {H["packets per trip"][i] if i < H["trips"] else 0}')
        w.delay(ONE_WAY, rate='50mbit'); W = window()
        print('\n5,000,000 bytes on a line of 50 Mbit/s, 80 ms per trip')
        for name, box in (('window of 64 KiB', 65536), ('window chosen by Linux', 0)):
            w.run('laptop', 'ip tcp_metrics flush'); w.run('front', 'ip tcp_metrics flush')
            cap = w.capture('laptop'); got, ms = get(w, W['size'], box); rows = cap.stop()
            print(f'  {name:<24} {ms / 1000:5.2f} s   {got * 8 / ms / 1000:5.1f} Mbit/s   {trips(rows)} trips   largest window offered: {max(r["room"] for r in rows if r["frm"] == "laptop" and r["flags"] == ["ACK"])} bytes')
        print(f'  by hand: 64 KiB per trip gives {W["bytes per second with the small window"]} bytes per second, {W["seconds with the small window"]} s; the line alone needs {W["seconds at line speed"]} s; the window that fills it: {W["window that fills the line"]} bytes')
