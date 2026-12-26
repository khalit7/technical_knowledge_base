"""Fifty small packets a second, as speech has, over UDP or TCP. sound.py listen udp|tcp n   and   sound.py speak udp|tcp n. All computers of the world share one clock."""
import json, socket, struct, sys, time
who, kind, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); K = socket.SOCK_DGRAM if kind == 'udp' else socket.SOCK_STREAM; s = socket.socket(socket.AF_INET, K); SIZE = 160
if who == 'speak':
    s.connect(('203.0.113.10', 5004)); time.sleep(.2)
    if kind == 'tcp': s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    t0 = time.monotonic()
    for i in range(n): time.sleep(max(0, t0 + i * .02 - time.monotonic())); s.send(struct.pack('>Id', i, time.monotonic()) + bytes(SIZE - 12))
    time.sleep(.5)
else:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('0.0.0.0', 5004)); out, b = [], b''
    if kind == 'tcp': s.listen(); s, _ = s.accept()
    s.settimeout(3)
    try:
        while len(out) < n:
            d = s.recv(4096); now = time.monotonic(); b += d
            if not d: break
            while len(b) >= SIZE: i, t = struct.unpack('>Id', b[:12]); out.append([i, round((now - t) * 1000, 1)]); b = b[SIZE:]
    except TimeoutError: pass
    print(json.dumps(out))
