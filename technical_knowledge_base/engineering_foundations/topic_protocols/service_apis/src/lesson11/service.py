"""The chat service of lesson 11: the world's app (../../src/world/services/app.py) with the design that the lesson teaches.
POST /v1/credits  a purchase. With an Idempotency-Key the server remembers key, fingerprint of the content and answer for 24 hours: same again 200 with the old answer,
                  another content 422, the first one still at work 409. A request that is refused (400) is not remembered.
The life of a key's line: written first, without an answer ("working"); then the credits and the answer in one step; after 24 hours forgotten.
GET  /v1/chats?page=2&size=3  pages by number;  GET /v1/chats?limit=3&after=<mark>  pages by a mark;  POST /v1/chats  a new chat (201)
POST /v1/jobs 202;  GET /v1/jobs/<id>  working, done, failed (or cancelled);  POST /v1/jobs/<id>/cancel
POST /v1/messages  with RateLimit headers when a limit is set;  GET /openapi.json  the description of one call
GET /old/delete_chat?id=2 and POST /old/buy  two bad examples;  POST /set  only for the recording: slow answers, a clock that jumps by 25 hours (POST /later), changes of the API"""
import base64, hashlib, io, json, os, threading, time, urllib.parse
import app as A
TITLES = ['About the sky', 'Rainbows', 'Sunsets', 'Clouds', 'Snow', 'Stars']
KEEP = 24 * 3600
DESCRIPTION = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'openapi.json')))
lock, Z = threading.RLock(), {}
def start(): Z.update(chats={i + 1: t for i, t in enumerate(TITLES)}, credits=0, memory={}, jobs={}, clock=0, late=[], work=0, change='', minute=[0, 0], limit=0)
start()
now = lambda: time.time() + Z['clock']
pack = lambda o: base64.urlsafe_b64encode(json.dumps(o, separators=(',', ':')).encode()).decode().rstrip('=')
unpack = lambda t: json.loads(base64.urlsafe_b64decode(t + '=' * (-len(t) % 4)))


class Service(A.App):
    def body(s):
        s.raw = s.rfile.read(int(s.headers.get('Content-Length', 0)))
        try: q = json.loads(s.raw or b'{}')
        except ValueError: q = None
        return q if isinstance(q, dict) else None

    def do_GET(s):
        path, _, query = s.path.partition('?'); q = dict(urllib.parse.parse_qsl(query)); part = path.split('/')
        if path == '/v1/credits': return s.reply(200, {'credits': Z['credits']})
        if path == '/openapi.json': return s.reply(200, DESCRIPTION)
        if path == '/v1/chats':
            with lock: L = [{'id': i, 'title': t} for i, t in sorted(Z['chats'].items(), reverse=True)]                   # the newest first
            if 'page' in q: n, k = int(q['page']), int(q.get('size', 3)); return s.reply(200, {'chats': L[(n - 1) * k:n * k]})
            k = int(q.get('limit', 3))
            if 'after' in q: old = unpack(q['after'])['older_than']; L = [c for c in L if c['id'] < old]
            return s.reply(200, {'chats': L[:k], 'next': pack({'older_than': L[k - 1]['id']}) if len(L) > k else None})
        if path == '/old/delete_chat': return s.reply(200, {'deleted': Z['chats'].pop(int(q['id']), None)})
        if path.startswith('/v1/jobs/') and len(part) == 4:
            j = Z['jobs'].get(part[3]); return s.reply(200, s.job(j), **({'Retry_After': '20'} if s.job(j)['status'] in ('working', 'waiting') else {})) if j else s.error(404, 'not_found', f'nothing at {path}')
        return super().do_GET()

    def job(s, j):
        a = j['answer']; o = {'job': j['id']}
        if j.get('cancelled'): return dict(o, status='cancelled')
        if not a.end: return dict(o, status='waiting' if Z['change'] == 'waiting' and time.time() - j['at'] < 1 else 'working')
        return dict(o, status='done', answer=''.join(a.pieces)) if a.end == 'done' else dict(o, status='failed', error={'type': 'model_failed', 'message': 'The model did not answer.'})

    def do_POST(s):
        q = s.body(); path = s.path; part = path.split('/')
        if path == '/set': start(); Z.update(q); return s.reply(200, b'ok', 'text/plain')
        if path == '/later': Z['clock'] += 25 * 3600; return s.reply(200, b'ok', 'text/plain')
        if q is None: return s.error(400, 'not_json', 'the body is not JSON')
        if path in ('/v1/credits', '/v2/credits'): return s.buy(q, path[2] == '2')
        if path == '/old/buy':
            if not isinstance(q.get('amount'), int) or q['amount'] < 5: return s.reply(200, {'ok': False, 'msg': 'Something went wrong'})
            return s.buy(q)
        if path == '/v1/chats':
            with lock: n = max(Z['chats'], default=0) + 1; Z['chats'][n] = q['title']
            return s.reply(201, {'id': n, 'title': q['title']}, Location=f'/v1/chats/{n}')
        if path == '/v1/jobs':
            a = A.Answer(q['question']); n = f'job_{len(Z["jobs"]) + 1}'; Z['jobs'][n] = j = {'id': n, 'answer': a, 'at': time.time()}
            return s.reply(202, s.job(j), Location=f'/v1/jobs/{n}')
        if path.startswith('/v1/jobs/') and path.endswith('/cancel'):
            j = Z['jobs'].get(part[3])
            if not j: return s.error(404, 'not_found', f'nothing at {path}')
            if not j['answer'].end: j['cancelled'] = True
            return s.reply(200, s.job(j))
        if path == '/v1/messages': return s.ask(q)
        return s.error(404, 'not_found', f'nothing at {path}')

    def ask(s, q):
        h, L = {}, Z['limit']
        if L:
            with lock:
                m, left = int(time.time() // 60), 60 - int(time.time() % 60); Z['minute'] = [m, Z['minute'][1] + 1 if Z['minute'][0] == m else 1]; used = Z['minute'][1]
            h = {'RateLimit_Policy': f'"questions";q={L};w=60', 'RateLimit': f'"questions";a={max(0, L - used)};w={left}'}
            if used > L: return s.error(429, 'too_many_requests', f'at most {L} questions per minute', Retry_After=str(left), **h)
        a = A.Answer(q['question']); text = ''.join(p for _, p in a.read())
        return s.reply(200, {'id': a.id, 'answer': text}, **h) if a.end == 'done' else s.error(502, 'model_failed', 'The model did not answer.', **h)

    def buy(s, q, v2=False):
        """the checks first, then the memory, then the effect"""
        n, C, key = q.get('amount'), Z['change'], s.headers.get('Idempotency-Key')
        if type(n) is not int: return s.reply(400, {'error': {'type': 'wrong_type', 'field': 'amount', 'message': '"amount" must be a whole number.'}})
        if n < 5: return s.reply(400, {'error': {'type': 'amount_too_small', 'field': 'amount', 'smallest': 5, 'message': 'The smallest purchase is 5 credits.'}})
        if C == 'required' and 'reason' not in q: return s.reply(400, {'error': {'type': 'missing', 'field': 'reason', 'message': '"reason" is missing.'}})
        mark = hashlib.sha256(s.raw).hexdigest()
        if key:
            with lock:
                old = Z['memory'].get(key)
                if old and old['until'] <= now(): del Z['memory'][key]; old = None
                if old and old['mark'] != mark: return s.error(422, 'key_reused', 'this Idempotency-Key was used for a different request')
                if old and old['answer'] is None: return s.error(409, 'still_working', 'the first request with this Idempotency-Key is not finished')
                if old: return s.reply(200, old['answer'], Idempotent_Replayed='true')
                # 1. the line first, still without an answer: from now on a second try meets the 409
                Z['memory'][key] = {'mark': mark, 'answer': None, 'until': now() + KEEP}
        time.sleep(Z['work'] / 1000)                                                    # work that takes a while, for the 409
        with lock:                                                                      # 2. the credits and the kept answer in one step
            Z['credits'] += n; c = Z['credits']; a = {'bought': n, 'credits': c}
            if v2 or C == 'rename': a = {'bought': n, 'balance': c}
            if C == 'more': a['currency'] = 'EUR'
            if C == 'text': a['credits'] = str(c)
            if C == 'hundredths': a['credits'] = c * 100
            if key: Z['memory'][key]['answer'] = a
        if Z['late']: time.sleep(Z['late'].pop(0) / 1000)                               # the credits are booked, only the answer is late
        s.reply(200, a)


if __name__ == '__main__': A.ThreadingHTTPServer(('0.0.0.0', 8000), Service).serve_forever()
