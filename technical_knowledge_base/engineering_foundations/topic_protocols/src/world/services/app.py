"""The chat service's app: a small API in plain JSON, with Python's standard library (PyJWT only for the signed token). nginx stands in front of it.
POST /v1/messages {"question": .., "stream": true}   the answer, whole or as events; GET /v1/messages/<id>/events goes on after Last-Event-ID
POST /v1/credits  {"amount": 20}                     buys credits; with an Idempotency-Key the same request has one effect; GET /v1/credits
POST /v1/jobs     {"question": .., "webhook": url}   answers 202 at once and reports back later, signed
GET, PUT /v1/chats/1                                the title of a chat, with an ETag; a PUT with If-Match changes it only if nobody else did
GET  /v1/me       says who you are, by API key, cookie or signed token;  POST /login, POST /logout, POST /v1/token
GET  /connect-calendar and /callback                 the app as OAuth client (connect.py);  GET /files/notes.txt: 100,000 bytes;  GET /health"""
import base64, hashlib, hmac, http.client, json, secrets, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
STATE = '/run/world/state/app.json'
API_KEYS = {hashlib.sha256(b'demo-key-ana-not-real').hexdigest(): 'ana'}          # only a fingerprint of the key is kept
PASSWORDS = {'ana': 'demo-password'}
TOKEN_SECRET, WEBHOOK_SECRET = b'demo-token-secret-of-chat-test-not-real', b'demo-webhook-secret-not-real'
chat = {'title': 'About the sky'}
sessions, credits, done_before, answers, count = {}, {'ana': 0}, {}, {}, {'n': 0, 'minute': [0, 0]}
lock = threading.Lock()


class Answer:
    """One answer being written: a list of word pieces that grows. Readers wait on it, so a reader that comes back can go on."""
    def __init__(s, question):
        with lock: count['n'] += 1; s.id = f'msg_{count["n"]}'
        s.pieces, s.end, s.new = [], None, threading.Condition(); answers[s.id] = s; threading.Thread(target=s.write, args=(question,), daemon=True).start()
    def add(s, piece=None, end=None):
        with s.new:
            if piece is not None: s.pieces.append(piece)
            s.end = end; s.new.notify_all()
    def write(s, question):
        try:
            c = http.client.HTTPConnection('10.0.0.12', 9000, timeout=300); c.request('POST', '/generate', json.dumps({'question': question}), {'Content-Type': 'application/json'}); r = c.getresponse()
            if r.status != 200: return s.add(end='error: the model answered ' + str(r.status))
            for line in r:
                m = json.loads(line)
                if 'end' in m: return s.add(end='done')
                s.add(m['piece'])
            s.add(end='error: the model broke off')
        except Exception as e: s.add(end=f'error: {type(e).__name__}')
    def read(s, after=0):
        while True:
            with s.new:
                s.new.wait_for(lambda: len(s.pieces) > after or s.end)
                new, end = s.pieces[after:], s.end
            for p in new: after += 1; yield after, p
            if end and after == len(s.pieces): return


etag = lambda: '"' + hashlib.sha256(json.dumps(chat).encode()).hexdigest()[:8] + '"'                     # changes whenever the chat changes


def who(h):
    key, auth = h.get('x-api-key'), h.get('Authorization', '')
    if key: return API_KEYS.get(hashlib.sha256(key.encode()).hexdigest()), 'API key'
    if auth.startswith('Bearer '):
        import jwt
        try: return jwt.decode(auth[7:], TOKEN_SECRET, algorithms=['HS256'], audience='chat.test')['sub'], 'signed token'
        except jwt.PyJWTError as e: return None, f'{type(e).__name__}: {e}'
    for c in h.get('Cookie', '').split('; '):
        if c.startswith('login='): return sessions.get(c[6:]), 'cookie'
    return None, 'nothing sent'


def signed(body, key=WEBHOOK_SECRET, now=None, id=None):
    """headers of a signed webhook, as in Standard Webhooks: HMAC-SHA256 over id.time.body"""
    id, t = id or 'evt_1', str(int(now or time.time())); return {'webhook-id': id, 'webhook-timestamp': t, 'webhook-signature': 'v1,' + base64.b64encode(hmac.new(key, f'{id}.{t}.'.encode() + body, hashlib.sha256).digest()).decode()}


class App(BaseHTTPRequestHandler):
    protocol_version, server_version, sys_version = 'HTTP/1.1', 'chat', ''
    def log_message(s, f, *a): print(f % a, flush=True)
    def reply(s, status, body=b'', kind='application/json', **headers):
        if not isinstance(body, bytes): body = json.dumps(body).encode()
        s.send_response(status); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(body)))
        for k, v in headers.items(): s.send_header(k.replace('_', '-'), v)
        s._headers_buffer.append(b'\r\n' + body); s.flush_headers()                 # headers and body in one piece
    def error(s, status, kind, text, **h): s.reply(status, {'error': {'type': kind, 'message': text}}, **h)
    def events(s, a, after=0):
        s.send_response(200); s.send_header('Content-Type', 'text/event-stream'); s.send_header('Cache-Control', 'no-store'); s.send_header('Transfer-Encoding', 'chunked'); s.end_headers()
        def chunk(t): b = t.encode(); s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)); s.wfile.flush()
        try:
            for i, p in a.read(after): chunk(f'id: {a.id}/{i}\nevent: piece\ndata: {json.dumps({"text": p})}\n\n')
            if a.end != 'done':
                chunk(f'event: error\ndata: {json.dumps({"message": a.end})}\n\n')
            else: chunk(f'event: done\ndata: {json.dumps({"pieces": len(a.pieces)})}\n\n')
            s.wfile.write(b'0\r\n\r\n')
        except (BrokenPipeError, ConnectionResetError): print('the reader is gone', flush=True); s.close_connection = True

    def do_GET(s):
        path, _, query = s.path.partition('?'); part = path.split('/')
        if path == '/health': return s.reply(200, b'ok\n', 'text/plain')
        if path == '/files/notes.txt': return s.reply(200, (b'The sky is blue. ' * 5883)[:100000], 'text/plain')
        if path.startswith('/v1/messages/') and path.endswith('/events'):
            a = answers.get(part[3]); return s.events(a, int((s.headers.get('Last-Event-ID') or '/0').split('/')[1])) if a else s.error(404, 'not_found', 'no such message')
        if path == '/v1/chats/1':
            if s.headers.get('If-None-Match') == etag(): s.send_response(304); s.send_header('ETag', etag()); s.end_headers(); return
            return s.reply(200, chat, ETag=etag())
        if path == '/v1/credits': return s.reply(200, {'credits': credits['ana']})
        if path == '/v1/me':
            name, how = who(s.headers); return s.reply(200, {'name': name, 'known by': how}) if name else s.error(401, 'not_logged_in', how if ' ' in how and how != 'API key' else f'this {how} is not known', WWW_Authenticate='Bearer')
        if path in ('/connect-calendar', '/callback'): import connect; return connect.handle(s, path, query)
        s.error(404, 'not_found', f'nothing at {path}')

    def do_PUT(s):
        raw = s.rfile.read(int(s.headers.get('Content-Length', 0)))
        if s.path != '/v1/chats/1': return s.error(404, 'not_found', f'nothing at {s.path}')
        with lock:
            wanted = s.headers.get('If-Match')
            if not wanted: return s.error(428, 'precondition_required', 'send If-Match with the ETag you have read')
            if wanted != etag(): return s.error(412, 'changed_meanwhile', 'somebody else changed this chat since you read it', ETag=etag())
            chat['title'] = json.loads(raw)['title']; return s.reply(200, chat, ETag=etag())

    def do_POST(s):
        raw = s.rfile.read(int(s.headers.get('Content-Length', 0))); o = json.load(open(STATE))
        try: q = json.loads(raw or b'{}')
        except ValueError: return s.error(400, 'bad_request', 'the body is not JSON')
        if s.path == '/v1/messages':
            time.sleep(o['slow_ms'] / 1000)
            if not isinstance(q, dict) or not isinstance(q.get('question'), str): return s.error(400, 'bad_request', '"question" is missing')
            if o['limit']:
                with lock:
                    m = int(time.time() // 60); count['minute'] = [m, count['minute'][1] + 1 if count['minute'][0] == m else 1]
                    if count['minute'][1] > o['limit']: return s.error(429, 'too_many_requests', f'at most {o["limit"]} questions per minute', Retry_After=str(60 - int(time.time() % 60)))
            a = Answer(q['question'])
            if q.get('stream'): return s.events(a)
            text = ''.join(p for _, p in a.read())
            return s.reply(200, {'id': a.id, 'answer': text}) if a.end == 'done' else s.error(502, 'model_failed', a.end)
        if s.path == '/v1/credits':
            key = s.headers.get('Idempotency-Key'); print_hash = hashlib.sha256(raw).hexdigest()
            with lock:
                if key in done_before:
                    old_hash, answer = done_before[key]
                    return s.reply(200, answer, Idempotent_Replayed='true') if old_hash == print_hash else s.error(422, 'key_reused', 'this Idempotency-Key was used for a different request')
                credits['ana'] += q['amount']; answer = {'bought': q['amount'], 'credits': credits['ana']}
                if key: done_before[key] = (print_hash, answer)
            time.sleep(o['slow_ms'] / 1000)                                         # the money is booked, only the answer is late
            return s.reply(200, answer)
        if s.path == '/v1/jobs':
            a = Answer(q['question'])
            def report():
                text = ''.join(p for _, p in a.read()); body = json.dumps({'type': 'answer.finished', 'job': a.id, 'answer': text}).encode()
                r = urllib.request.Request(q['webhook'], body, dict(signed(body, id='evt_' + a.id), **{'Content-Type': 'application/json'}))
                for wait in (0, 1, 2):
                    time.sleep(wait)
                    try: print('webhook', urllib.request.urlopen(r, timeout=5).status, flush=True); return
                    except Exception as e: print('webhook', e, flush=True)
            threading.Thread(target=report, daemon=True).start(); return s.reply(202, {'job': a.id, 'status': 'working'})
        if s.path == '/login':
            if PASSWORDS.get(q.get('name')) != q.get('password'): return s.error(401, 'wrong_password', 'name or password is wrong')
            sid = secrets.token_urlsafe(16); sessions[sid] = q['name']; return s.reply(200, {'hello': q['name']}, Set_Cookie=f'login={sid}; Path=/; Max-Age=3600; HttpOnly; Secure; SameSite=Lax')
        if s.path == '/logout':
            for c in s.headers.get('Cookie', '').split('; '): sessions.pop(c[6:], None)
            return s.reply(204, b'', Set_Cookie='login=; Path=/; Max-Age=0')
        if s.path == '/v1/token':
            import jwt; name, how = who(s.headers); t = int(time.time())
            return s.reply(200, {'token': jwt.encode({'iss': 'chat.test', 'aud': 'chat.test', 'sub': name, 'iat': t, 'exp': t + q.get('seconds', 600)}, TOKEN_SECRET, 'HS256')}) if name else s.error(401, 'not_logged_in', how)
        s.error(404, 'not_found', f'nothing at {s.path}')


ThreadingHTTPServer.request_queue_size = 64; ThreadingHTTPServer.daemon_threads = True
if __name__ == '__main__': ThreadingHTTPServer(('0.0.0.0', 8000), App).serve_forever()
