"""python many.py BYTES CONNECTIONS [ROOM [PORT]]: fetches BYTES in equal parts, each part over a connection of its own."""
import socket, sys, threading, time

size, n = int(sys.argv[1]), int(sys.argv[2])

def part():
    s = socket.socket()
    if len(sys.argv) > 3 and int(sys.argv[3]):
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, int(sys.argv[3]))
    s.connect(("203.0.113.10", int(sys.argv[4]) if len(sys.argv) > 4 else 7000))
    ready.wait()                                        # start the clock when all are connected
    s.sendall(f"{size // n}\n".encode())
    left = size // n
    while left:
        left -= len(s.recv(1_000_000))

ready = threading.Barrier(n + 1)
threads = [threading.Thread(target=part) for _ in range(n)]
for t in threads: t.start()
ready.wait()
start = time.perf_counter()
for t in threads: t.join()
print(f"all {size:,} bytes over {n} connections after {time.perf_counter() - start:.2f} s")
