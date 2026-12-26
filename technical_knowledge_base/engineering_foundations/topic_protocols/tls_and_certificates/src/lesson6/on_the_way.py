"""Stands on the middle router in the server's place and passes everything on. how: none; word (changes the answer of an open connection); up:N or down:N (turns over one bit in the N-th TLS record that way, from 0)."""
import socket, struct, sys, threading
how, port = sys.argv[1], int(sys.argv[2]); L = socket.create_server(('0.0.0.0', 9999))


def copy(a, b, d):
    buf, n = b'', 0
    try:
        while x := a.recv(65536):
            if port == 80: b.sendall(x.replace(b'is blue', b'is pink') if how == 'word' and d == 'down' else x); continue
            buf += x
            while len(buf) >= 5 and len(buf) >= (z := 5 + struct.unpack('>H', buf[3:5])[0]):
                r, buf = bytearray(buf[:z]), buf[z:]
                if how == f'{d}:{n}': i = 20; r[i] ^= 1; print(f'record {n} {d}, {z} bytes: byte {i} was {r[i] ^ 1:08b}, now {r[i]:08b}', flush=True)     # byte 20: in a hello inside its random number
                b.sendall(r); n += 1
        b.shutdown(socket.SHUT_WR)
    except OSError: pass


while True:
    c, _ = L.accept(); s = socket.create_connection(('203.0.113.10', port))
    for x in (c, s): x.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    for q in ((c, s, 'up'), (s, c, 'down')): threading.Thread(target=copy, args=q, daemon=True).start()
