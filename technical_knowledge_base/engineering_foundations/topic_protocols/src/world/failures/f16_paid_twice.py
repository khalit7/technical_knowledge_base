"""Lesson 11: the answer of a payment is lost on the way; the program asks again, without an Idempotency-Key: paid twice."""
from fail import *
head(11, 'repeated without a key')
PAY = r'''
import httpx, ssl
c = httpx.Client(verify=ssl.create_default_context(), timeout=1)
for i in (1, 2):
    try: print('try', i, c.post('https://chat.test/v1/credits', json={'amount': 20}).json()); break
    except httpx.TimeoutException as e: print('try', i, type(e).__name__, e)
'''
import threading
with World('front', 'app') as w: w.app_state(slow_ms=1500); threading.Timer(1.4, w.app_state).start(); print(w.run('laptop', [PY, '-c', PAY])); w.show('laptop', 'curl -s https://chat.test/v1/credits')
