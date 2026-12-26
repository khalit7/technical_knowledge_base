"""What the failure scripts share: ask with curl and with Python, print the exact error text."""
from netw import *
BODY = '{"question":"What colour is the sky?"}'
ASK = r'''
import sys, time, httpx, ssl
t = time.perf_counter()
try: r = httpx.post(sys.argv[1], content=sys.argv[2], headers={'content-type': 'application/json'}, timeout=float(sys.argv[3]), verify=ssl.create_default_context()); print(r.status_code, r.text[:200])
except Exception as e: print(f'{type(e).__module__}.{type(e).__name__}: {e}')
print(f'after {time.perf_counter() - t:.2f} s')
'''
def curl(w, url='https://chat.test/v1/messages', extra='', body=BODY): return w.show('laptop', f"curl -sS {extra} {url} --json '{body}'")
def python(w, url='https://chat.test/v1/messages', timeout=5): print('laptop$ python: httpx.post(...)'); print(w.run('laptop', [PY, '-c', ASK, url, BODY, str(timeout)])); print()
