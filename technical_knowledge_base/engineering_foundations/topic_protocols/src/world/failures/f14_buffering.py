"""Lesson 13: a proxy that collects the answer before it passes it on: every word piece is right, and all come at the end."""
from fail import *
head(13, 'a proxy that buffers the stream')
SEE = r'''
import httpx, json, ssl, time
t = time.perf_counter()
with httpx.stream('POST', 'https://chat.test/v1/messages', json={'question': 'What colour is the sky?', 'stream': True}, verify=ssl.create_default_context()) as r:
    print([(round((time.perf_counter() - t) * 1000), json.loads(l[6:])['text']) for l in r.iter_lines() if l.startswith('data: {"text"')])
'''
with World('front', 'app') as w:
    for b in (False, True): w.start_front(buffering=b); print('proxy_buffering', 'on ' if b else 'off', w.run('laptop', [PY, '-c', SEE]))
