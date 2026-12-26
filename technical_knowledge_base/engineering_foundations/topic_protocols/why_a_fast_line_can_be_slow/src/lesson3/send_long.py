"""The server for the long test of Advanced: it sends without end, 1 MB at a time, until the caller leaves."""
import socket, threading

def answer(conn):
    try:
        conn.recv(100)
        while True:
            conn.sendall(PART)
    except OSError:
        pass

PART = b"x" * 1_000_000
server = socket.create_server(("0.0.0.0", 7006), backlog=64)
while True:
    conn, _ = server.accept()
    threading.Thread(target=answer, args=(conn,), daemon=True).start()
