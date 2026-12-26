"""The server's program for word pieces: one piece every 50 ms, five of them. The caller's first byte: n sets TCP_NODELAY, - does not, c does not and closes the connection after the last piece. q before them is an earlier question."""
import socket, time

server = socket.create_server(("0.0.0.0", 7003))
while True:
    conn, _ = server.accept()
    how = conn.recv(1)
    while how == b"q":                                  # an earlier question on the same connection, with a short answer
        conn.sendall(b"ok"); how = conn.recv(1)
    if how == b"n":
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    start = time.perf_counter()
    for i, piece in enumerate(["The", " sky", " is", " blue", "."]):
        time.sleep(max(0, start + i * .05 - time.perf_counter()))
        conn.sendall(piece.encode())
    if how != b"c":
        conn.recv(1)                                    # the connection stays open until the caller closes it
    conn.close()
