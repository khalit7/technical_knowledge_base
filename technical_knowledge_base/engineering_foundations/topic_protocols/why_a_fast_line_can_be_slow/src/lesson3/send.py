"""The server's program: it reads how many bytes are wanted and sends that many."""
import socket, threading

def answer(conn):
    for line in conn.makefile("r"):            # one wish for each line, so a connection can be used again
        conn.sendall(b"x" * int(line))

server = socket.create_server(("0.0.0.0", 7000), backlog=64)
while True:
    conn, _ = server.accept()
    threading.Thread(target=answer, args=(conn,), daemon=True).start()
