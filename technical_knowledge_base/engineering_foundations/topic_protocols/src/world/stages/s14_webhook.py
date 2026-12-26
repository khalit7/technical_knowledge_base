"""Lesson 14: a job that reports back: the chat service calls the customer's server, with a signature. Then three messages that must not be believed or not be counted twice."""
from netw import *
SEND = r'''
import json, sys, urllib.request, urllib.error; sys.path.insert(0, '/world/services')
from app import signed; import time
body = json.dumps({'type': 'answer.finished', 'job': 'msg_9', 'answer': 'The sky is green.'}).encode()
def go(title, body, h):
    try: r = urllib.request.urlopen(urllib.request.Request('https://customer.test/hook', body, h)); print(f'{title:<34}', r.status, r.read().decode())
    except urllib.error.HTTPError as e: print(f'{title:<34}', e.code, e.read().decode())
h = signed(body, id='evt_9'); go('signed well', body, h); go('the same message again', body, h); go('one word changed on the way', body.replace(b'green', b'black'), h); go('signed with another secret', body, signed(body, b'not the secret', id='evt_10')); go('signed well, ten minutes old', body, signed(body, now=time.time() - 600, id='evt_11'))
'''
if __name__ == '__main__':
    head(14, 'a webhook with a signature')
    with World('front', 'app', 'customer') as w:
        w.show('laptop', "curl -si --http1.1 https://chat.test/v1/jobs --json '{\"question\": \"What colour is the sky?\", \"webhook\": \"https://customer.test/hook\"}'"); time.sleep(1.2)
        print("log of the customer's server:"); print(w.log('customer@customer')); print('log of the app:', w.log('app').strip().splitlines()[-1]); print(); print(w.run('app', [PY, '-c', SEND]))
