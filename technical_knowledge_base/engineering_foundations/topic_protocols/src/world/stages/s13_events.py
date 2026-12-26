"""Lesson 13: the answer as events (server-sent events), as they arrive; cut in the middle; resumed after the last one that came."""
from netw import *
READ = r'''
import socket, sys, time
s = socket.create_connection(('chat.test', 80)); s.sendall(sys.argv[1].encode().decode('unicode_escape').encode()); t0 = time.perf_counter(); n = int(sys.argv[2]); got = b''
while True:
    b = s.recv(4096)
    if not b: break
    got += b; print(f'{(time.perf_counter() - t0) * 1000:6.0f} ms  {len(b):>4} bytes  {b.decode()!r}', flush=True)
    if got.count(b'event: piece') >= n: s.close(); print('        the laptop closes the connection'); break
    if b'\r\n0\r\n\r\n' in got: break
'''
if __name__ == '__main__':
    head(13, 'an answer as events')
    with World('front', 'app') as w:
        w.show('laptop', "curl -sN http://chat.test/v1/messages --json '{\"question\":\"What colour is the sky?\",\"stream\":true}'")
        b = '{"question":"What colour is the sky?","stream":true}'; req = f'POST /v1/messages HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: {len(b)}\r\n\r\n{b}'
        e = lambda t: t.encode('unicode_escape').decode()
        print('\n-- the bytes, as they arrive'); print(w.run('laptop', [PY, '-c', READ, e(req), '99']))
        print('\n-- cut after two pieces'); print(w.run('laptop', [PY, '-c', READ, e(req), '2'])); time.sleep(.5)
        print('\n-- go on after the last one that came'); w.show('laptop', "curl -sN http://chat.test/v1/messages/msg_3/events -H 'Last-Event-ID: msg_3/2'")
