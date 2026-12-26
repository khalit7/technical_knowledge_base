"""The other side of two_writes.py: it answers each time it has 200 bytes."""
import socket

server = socket.create_server(("0.0.0.0", 7002))
while True:
    conn, _ = server.accept()
    got = 0
    while part := conn.recv(1000):
        got += len(part)
        if got == 200:
            conn.sendall(b"ok"); got = 0
