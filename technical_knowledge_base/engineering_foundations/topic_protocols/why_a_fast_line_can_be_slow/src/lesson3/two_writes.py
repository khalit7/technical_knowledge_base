"""python two_writes.py ADDRESS [nodelay]: sends a question in two parts, waits for the answer, five times."""
import socket, sys, time

s = socket.create_connection((sys.argv[1], 7002))
if "nodelay" in sys.argv:
    s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
for turn in range(5):
    start = time.perf_counter()
    s.sendall(b"a" * 100)                               # part 1
    s.sendall(b"b" * 100)                               # part 2
    s.recv(100)                                         # the server answers when it has all 200 bytes
    print(f"{(time.perf_counter() - start) * 1000:.1f} ms")
