"""Asks, reads, and closes the connection so many ms after asking. Prints: when it asked, when it left (ms, clock of the container), events read"""
import socket, sys, time
s = socket.create_connection(('chat.test', 80)); s.sendall(sys.argv[1].encode()); t0 = time.time(); end = t0 + int(sys.argv[2]) / 1000; got = b''
while (left := end - time.time()) > 0:
    s.settimeout(left)
    try: got += s.recv(65536)
    except TimeoutError: break
s.close(); print(t0 * 1000, time.time() * 1000, got.count(b'event: piece'))
