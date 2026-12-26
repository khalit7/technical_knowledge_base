"""python get.py BYTES [ROOM]: fetches BYTES over one connection and prints how long it took."""
import socket, sys, time

size = int(sys.argv[1])
s = socket.socket()
if len(sys.argv) > 2:                                   # the setting: how much room to reserve
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, int(sys.argv[2]))
s.connect(("203.0.113.10", 7000))

start = time.perf_counter()
s.sendall(f"{size}\n".encode())                         # ask for that many bytes
got = len(s.recv(1_000_000))
first = time.perf_counter() - start
while got < size:
    got += len(s.recv(1_000_000))
print(f"first bytes after {first:.2f} s, all {size:,} after {time.perf_counter() - start:.2f} s")
