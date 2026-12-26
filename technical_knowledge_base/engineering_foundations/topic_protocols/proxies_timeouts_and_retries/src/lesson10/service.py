"""The chat service of lesson 10: the world's app (../../../src/world/services/app.py) with a few switches, read from /run/world/state/app10.json before each request.
  careful      look every tenth of a second whether the asker is still there; if not, hang up on the model
  signs        while the model is silent, send a comment line every so many seconds (streamed answers only)
  model_limit  how long a silence of the model the app accepts, in seconds
  fault        None, 'bug' (status 500), 'dies' (does the work, then breaks off without an answer)
  room         at most so many questions at once; each then takes 0.1 s and no model; more get 503
  refuse       [status, seconds, how many]: the next requests are refused, with Retry-After
A request may bring its own switches in "lab" (the live box: 1,152 settings at a tenth of the time)."""
import http.client, json, os, queue, select, socket, sys, threading, time
import app as W
F = '/run/world/state/app10.json'
BASE = dict(careful=False, signs=None, model_limit=300, fault=None, room=None, refuse=None)
n, inside, refused, jobs, lock = {'req': 0}, {'n': 0}, {'n': 0}, {}, threading.Lock()
def log(*a): print(f'{time.time():.3f}', *a, flush=True)
def gone(c): return bool(select.select([c], [], [], 0)[0]) and c.recv(1, socket.MSG_PEEK) == b''


class App(W.App):
    def log_message(s, f, *a): pass
    def send_response(s, code, m=None):
        with lock: n['req'] += 1; s.req = f'req_{n["req"]}'
        super().send_response(code, m); s.send_header('request-id', s.req)
    def ask_model(s, q, o):
        """the model's lines, as they come, from a thread; so the app can look around while it waits"""
        c = http.client.HTTPConnection('10.0.0.12', 9000, timeout=o['model_limit']); Q = queue.Queue()
        def read():
            try:
                c.request('POST', '/generate', json.dumps(q), {'Content-Type': 'application/json'}); r = c.getresponse()
                if r.status != 200: return Q.put(('error', 502, 'model_failed', f'the model answered {r.status}'))
                for line in r:
                    m = json.loads(line); Q.put(('end',) if 'end' in m else ('piece', m['piece']))
                    if 'end' in m: return
                Q.put(('error', 502, 'model_failed', 'the model broke off'))
            except TimeoutError: Q.put(('error', 504, 'model_too_slow', f'the model was silent for {o["model_limit"]:g} s'))
            except Exception as e: Q.put(('error', 502, 'model_failed', type(e).__name__))
        threading.Thread(target=read, daemon=True).start(); return c, Q
    def messages(s, q, o, job=None):
        stream, mid = q.get('stream'), W.count
        with lock: mid['n'] += 1; name = f'msg_{mid["n"]}'
        log('app', name, 'begins'); c, Q = s.ask_model(q, o); words, said = [], time.monotonic()
        def chunk(t): nonlocal said; b = t.encode(); s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)); s.wfile.flush(); said = time.monotonic()
        try:
            if stream: s.send_response(200); s.send_header('Content-Type', 'text/event-stream'); s.send_header('Transfer-Encoding', 'chunked'); s.end_headers()
            while True:
                try: m = Q.get(timeout=.1 if not q.get('lab') else .02)
                except queue.Empty: m = None
                if m is None:
                    if o['careful'] and not job and gone(s.connection):
                        c.sock.shutdown(socket.SHUT_RDWR); c.close(); s.close_connection = True; return log('app', name, 'nobody is waiting: hangs up on the model after', len(words), 'words')
                    if stream and o['signs'] and time.monotonic() - said >= o['signs']: chunk(': still thinking\n\n')
                    continue
                if m[0] == 'piece':
                    words.append(m[1])
                    if job: job['words'] = len(words)
                    if stream: chunk(f'data: {json.dumps({"text": m[1]})}\n\n')
                elif m[0] == 'error':
                    log('app', name, 'error', m[1], m[3])
                    if job: job.update(status='failed'); return
                    if stream: chunk(f'event: error\ndata: {json.dumps({"message": m[3]})}\n\n'); s.wfile.write(b'0\r\n\r\n'); return
                    return s.error(*m[1:])
                else:
                    text = ''.join(words)
                    if job: job.update(status='done', answer=text)
                    elif stream: chunk(f'event: done\ndata: {json.dumps({"words": len(words)})}\n\n'); s.wfile.write(b'0\r\n\r\n')
                    else: s.reply(200, {'id': name, 'answer': text})
                    return log('app', name, 'finished:', len(words), 'words, status', 200)
        except (BrokenPipeError, ConnectionResetError):
            s.close_connection = True; log('app', name, 'could not write: the asker is gone, after', len(words), 'words')
            for _ in iter(lambda: Q.get()[0] == 'piece', False): words.append('')
            log('app', name, 'the model wrote', len(words), 'words')
    def turned_away(s, o):
        with lock: refused['n'] += 1; now = refused['n'] <= o['refuse'][2]
        if now: log('app refuses', o['refuse'][0]); s.error(o['refuse'][0], 'too_many_requests' if o['refuse'][0] == 429 else 'overloaded', 'come back later', Retry_After=str(o['refuse'][1]))
        return now
    def do_GET(s):
        o = dict(BASE, **(json.load(open(F)) if os.path.exists(F) else {}))
        if o['refuse'] and s.path.startswith('/v1/') and s.turned_away(o): return
        if s.path.startswith('/v1/jobs/'):
            j = jobs.get(s.path.rsplit('/', 1)[1]); return s.reply(200, j) if j else s.error(404, 'not_found', 'no such job')
        super().do_GET()
    def do_POST(s):
        o = dict(BASE, **(json.load(open(F)) if os.path.exists(F) else {}))
        if s.path not in ('/v1/messages', '/v1/jobs'): return super().do_POST()
        q = json.loads(s.rfile.read(int(s.headers.get('Content-Length', 0)))); o.update(q.get('lab') or {})
        if o['refuse'] and s.turned_away(o): return
        if o['room']:
            with lock: ok = inside['n'] < o['room']; inside['n'] += ok
            log('try', int(ok))
            if not ok: return s.error(503, 'overloaded', 'no room at the moment')
            time.sleep(.1)
            with lock: inside['n'] -= 1
            return s.reply(200, {'answer': 'The sky is blue.'})
        if o['fault'] == 'bug': log('app has a bug'); return s.error(500, 'internal_error', 'something broke here')
        if o['fault'] == 'dies':
            with lock: W.count['n'] += 1
            log('app does the work, then dies'); s.close_connection = True; s.connection.shutdown(socket.SHUT_RDWR); return
        if s.path == '/v1/jobs':
            with lock: W.count['n'] += 1; k = str(W.count['n']); jobs[k] = j = {'job': k, 'status': 'working', 'words': 0}
            threading.Thread(target=s.messages, args=(dict(q, stream=False), o, j), daemon=True).start(); return s.reply(202, {'job': k, 'status': 'working'}, Location=f'/v1/jobs/{k}')
        s.messages(q, o)


if __name__ == '__main__':
    if sys.argv[1:] == ['model']:
        import model as M
        class Model(M.Model):
            """the world's model, which also says in its log how many words it wrote; "lab" brings its own times; halt: after so many words it goes silent"""
            def do_POST(s):
                q = json.loads(s.rfile.read(int(s.headers.get('Content-Length', 0)))); o = dict(json.load(open(M.STATE)), **(q.get('lab') or {}).get('model', {}))
                if o['fail']: return s.send_error(500, 'model out of memory')
                s.send_response(200); s.send_header('Transfer-Encoding', 'chunked'); s.end_headers(); start, i = time.monotonic(), 0
                chunk = lambda b: (s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)), s.wfile.flush()); log('model begins')
                try:
                    for i, piece in enumerate(o['pieces'], 1): i > (o.get('halt') or 1e9) and time.sleep(900); time.sleep(max(0, start + (o['first_ms'] + (i - 1) * o['gap_ms']) / 1000 - time.monotonic())); chunk(json.dumps({'piece': piece}).encode() + b'\n')
                    chunk(b'{"end": true}\n'); s.wfile.write(b'0\r\n\r\n'); log('model has written', i, 'words: finished')
                except (BrokenPipeError, ConnectionResetError): s.close_connection = True; log('model stops: the app hung up. Words written:', i)
        W.ThreadingHTTPServer.request_queue_size = 512; W.ThreadingHTTPServer(('0.0.0.0', 9000), Model).serve_forever()
    W.ThreadingHTTPServer.request_queue_size = 512; W.ThreadingHTTPServer(('0.0.0.0', 8000), App).serve_forever()
