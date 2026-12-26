"""Lesson 5: the home router forgets a connection that was silent for 5 s (a real one: minutes to hours). The next question gets no answer at all. With a small sign of life every 2 s it works."""
from fail import *
head(5, 'an idle connection forgotten by the router')
TRY = r'''
import socket, sys, time
s = socket.create_connection(('203.0.113.10', 80), timeout=6)
if sys.argv[1] == 'alive': [s.setsockopt(*o) for o in ((socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1), (socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 2), (socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 2))]
q = b'GET /health HTTP/1.1\r\nHost: chat.test\r\n\r\n'; s.sendall(q); print('first question: ', s.recv(999).split(b'\r\n')[0].decode()); time.sleep(8); t = time.perf_counter()
try: s.sendall(q); print('8 s later:      ', s.recv(999).split(b'\r\n')[0].decode())
except Exception as e: print('8 s later:      ', f'{type(e).__name__}: {e}, after {time.perf_counter() - t:.1f} s')
'''
with World('front', 'app') as w:
    w.nat_idle(5)
    for how in ('silent', 'alive'): cap = w.capture('laptop', filt='tcp port 80'); print('--', how); print(w.run('laptop', [PY, '-c', TRY, how])); rows = cap.stop(); port = next(r['sport'] for r in rows if r['flags'] == ['SYN']); print_rows([r for r in rows if port in (r['sport'], r['dport'])])
