"""Lesson 5: the other side throws the connection away in the middle of a request (its program crashed or was restarted)."""
from fail import *
head(5, 'connection reset')
CRASH = "import socket, struct\ns = socket.create_server(('0.0.0.0', 7000))\nwhile True:\n    c, _ = s.accept(); c.recv(1000); c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0)); c.close()"
with World('front') as w: w.spawn('front', [PY, '-c', CRASH]); w.wait('front', 7000); w.run('laptop', 'dig chat.test'); cap = w.capture('laptop', filt='tcp port 7000'); curl(w, 'http://chat.test:7000/'); print_rows(cap.stop()); python(w, 'http://chat.test:7000/')
