"""Asks the chat service one question over a TCP connection and says how long it took."""
import socket, time

BODY = '{"question":"What colour is the sky?"}'
QUESTION = ("POST /v1/messages HTTP/1.1\r\n"
            "Host: chat.test\r\n"
            "Content-Type: application/json\r\n"
            f"Content-Length: {len(BODY)}\r\n"
            "\r\n" + BODY).encode()

start = time.perf_counter()
conn = socket.create_connection(("203.0.113.10", 80))
conn.sendall(QUESTION)
answer = b""
while not answer.endswith(b"}"):      # our answers end with this sign, and have only one
    piece = conn.recv(4096)
    if not piece:                     # the other side has closed too early
        raise ConnectionError("the answer is not complete")
    answer += piece
print(f"{(time.perf_counter() - start) * 1000:.0f} ms, {len(answer)} bytes")
conn.close()
