"""Runs on the laptop: every row of one, two or three steps, each from a fresh start (box.py starts it)."""
import itertools, json, httpx
c = httpx.Client(base_url='http://203.0.113.10', headers={'Host': 'chat.test'}); STEPS = [f'{k}|{n}' for k in ('none', 'order-7', 'order-8') for n in (20, 50)] + ['w']; res = {}
for n in (1, 2, 3):
    for row in itertools.product(STEPS, repeat=n):
        c.post('/set', json={}); got = []
        for s in row:
            if s == 'w': c.post('/later'); continue
            k, a = s.split('|'); r = c.post('/v1/credits', json={'amount': int(a)}, headers={} if k == 'none' else {'Idempotency-Key': k})
            got.append([r.status_code, r.text, 'idempotent-replayed' in r.headers])
        res[' '.join(row)] = dict(answers=got, balance=c.get('/v1/credits').json()['credits'])
print(json.dumps(res))
