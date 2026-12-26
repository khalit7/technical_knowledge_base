"""Asks chat.test the same question twice, on one connection, and says when each step is done."""
import json, socket, ssl, time

BODY = '{"question":"What colour is the sky?","stream":true}'
REQUEST = ("POST /v1/messages HTTP/1.1\r\n"
           "Host: chat.test\r\n"
           "Content-Type: application/json\r\n"
           f"Content-Length: {len(BODY)}\r\n"
           "\r\n" + BODY).encode()


def note(what):
    print(f"{(time.perf_counter() - start) * 1000:7.0f} ms  {what}")


def ask(number):
    conn.sendall(REQUEST)
    pieces = 0
    for row in answers:
        if row.startswith(b'data: {"text"'):
            pieces += 1
            note("piece: " + repr(json.loads(row[6:])["text"]))
            if pieces == 1:
                first = (time.perf_counter() - start) * 1000
        if row == b"0\r\n":                      # a part of length 0: the answer is over
            answers.readline()
            break
    print(f"question {number}: first word after {first:.0f} ms\n")


trusted = ssl.create_default_context()           # whom this computer trusts
start = time.perf_counter()                      # Ana presses Send
address = socket.gethostbyname("chat.test")
note("name: chat.test is " + address)
conn = socket.create_connection((address, 443))
conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)   # do not wait to collect more bytes before sending
note("connection: open")
conn = trusted.wrap_socket(conn, server_hostname="chat.test")
note("encryption key: agreed, nobody else can read from here on")
answers = conn.makefile("rb")                     # lets us read the answer one row at a time
ask(1)

start = time.perf_counter()                      # she presses Send again
ask(2)
