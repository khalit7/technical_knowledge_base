"""Sends a request over a plain connection and prints a JSON line [ms since sending, bytes, text] for everything one read brings. Arguments: request, number of events after which it leaves, address, port"""
import json, socket, sys, time
ask, leave, host, port = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
s = socket.create_connection((host, port)); s.sendall(ask.encode()); t0 = time.perf_counter(); got = b''
while True:
    b = s.recv(65536)
    if not b: break
    got += b; print(json.dumps([round((time.perf_counter() - t0) * 1000, 1), len(b), b.decode()]), flush=True)
    if got.count(b'event: piece') >= leave: s.close(); print(json.dumps([round((time.perf_counter() - t0) * 1000, 1), 0, 'left', time.time() * 1000])); break
    if got.endswith(b'\r\n0\r\n\r\n'): break
