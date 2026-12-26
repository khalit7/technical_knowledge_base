import json, socket, sys


def read_exactly(conn, n):
    """n bytes, however many reads that takes"""
    data = b""
    while len(data) < n:
        piece = conn.recv(n - len(data))
        if not piece:                                  # nothing more will come
            raise ConnectionError(f"only {len(data)} of {n} bytes")
        data += piece
    return data


def read_line(conn):
    """everything up to the next end of a line"""
    data = b""
    while not data.endswith(b"\n"):
        data += read_exactly(conn, 1)
    return data


conn = socket.create_connection(("203.0.113.10", 7001))
conn.sendall(sys.argv[1].encode() + b"\n")             # "short" or "long"
length = int(read_line(conn))
body = read_exactly(conn, length)
print("announced:", length, " received:", len(body))
print(len(json.loads(body)["answer"]), "letters")
