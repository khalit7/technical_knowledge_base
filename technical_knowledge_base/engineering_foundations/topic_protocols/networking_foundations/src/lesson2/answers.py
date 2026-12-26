"""The server of section 6. It is asked for "short" or "long" and sends one line with the number of bytes, then so many bytes of JSON."""
import json, socket

TEXT = {"short": "The sky is blue.", "long": " ".join(["The sky is blue."] * 180)}
server = socket.create_server(("", 7001))
print("ready")
while True:
    conn, who = server.accept()
    which = conn.recv(100).decode().strip()
    body = json.dumps({"answer": TEXT.get(which, "?")}).encode()
    conn.sendall(f"{len(body)}\n".encode() + body)
    conn.close()
