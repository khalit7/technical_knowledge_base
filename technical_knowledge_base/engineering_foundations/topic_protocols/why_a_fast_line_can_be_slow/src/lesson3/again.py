"""python again.py BYTES PAUSE [PORT]: fetches BYTES twice over the same connection, with PAUSE seconds in between."""
import socket, sys, time

size, pause = int(sys.argv[1]), float(sys.argv[2])
s = socket.create_connection(("203.0.113.10", int(sys.argv[3]) if len(sys.argv) > 3 else 7000))
for turn in ("first time ", "second time"):
    start = time.perf_counter()
    s.sendall(f"{size}\n".encode())
    got = 0
    while got < size:
        got += len(s.recv(1_000_000))
    print(f"{turn}: {(time.perf_counter() - start) * 1000:.0f} ms")
    time.sleep(pause)
