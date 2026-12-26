"""send.py on port 7005, but with 32 MB of memory for sending on each connection (SO_SNDBUFFORCE, which only an administrator may set). For Advanced: is the sender's memory the limit?"""
import socket, threading

def answer(conn):
    conn.setsockopt(socket.SOL_SOCKET, 32, 32_000_000)
    for line in conn.makefile("r"):
        conn.sendall(b"x" * int(line))

server = socket.create_server(("0.0.0.0", 7005), backlog=64)
while True:
    conn, _ = server.accept()
    threading.Thread(target=answer, args=(conn,), daemon=True).start()
