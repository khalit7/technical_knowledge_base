"""The chat service of lesson 8: the world's app (../../src/world/services/app.py) with a few more paths, so that every method and every family of status can be asked for.
GET /v1/chats?pinned=true&title=..   the chats, filtered;  POST /v1/chats  a new chat (only with Content-Type: application/json)
GET, PUT, PATCH, DELETE /v1/chats/<n>   PUT replaces the whole chat, PATCH only the fields it names. Chat 1 is the world's: shared, and a change needs If-Match.
GET /chats/<n>  the old path: 301;  GET /files/notes.txt  with ETag and Cache-Control: max-age=60;  a known path with another method: 405
POST /reset     only for the recording: chats as at the start"""
import hashlib, io, json, urllib.parse
import app as A
tag = lambda o: '"' + hashlib.sha256(o if isinstance(o, bytes) else json.dumps(o).encode()).hexdigest()[:8] + '"'
START = {'title': 'About the sky'}
more, top = {}, {'n': 1}
NOTES = (b'The sky is blue. ' * 5883)[:100000]


class Service(A.App):
    # the body is read before the method runs, whatever the method does with it: bytes left behind would be taken for the next request
    def handle_one_request(s): s.rfile = getattr(s, 'line', s.rfile); super().handle_one_request()
    def parse_request(s):
        if not super().parse_request(): return False
        s.line = s.rfile; s.raw = s.rfile.read(int(s.headers.get('Content-Length', 0))); s.rfile = io.BytesIO(s.raw); return True
    def item(s):
        p = s.path.partition('?')[0].split('/')
        return int(p[3]) if len(p) == 4 and p[1] == 'v1' and p[2] == 'chats' and p[3].isdigit() else None
    def json_type(s): return s.headers.get('Content-Type', '').split(';')[0].strip().lower() == 'application/json'
    def allowed(s):
        """the methods that this path knows, or None when there is nothing at it"""
        path = s.path.partition('?')[0]; n = s.item()
        if path == '/v1/messages': return 'POST'
        if path in ('/health', '/files/notes.txt'): return 'GET'
        if path == '/v1/chats': return 'GET, POST'
        if n == 1: return 'GET, PUT'
        if n in more: return 'GET, PUT, PATCH, DELETE'
    def wrong(s):
        a = s.allowed()
        return s.error(405, 'method_not_allowed', f'{s.path} does not know {s.command}', Allow=a) if a else s.error(404, 'not_found', f'nothing at {s.path}')

    def do_GET(s):
        path, _, query = s.path.partition('?'); n = s.item()
        if path == '/v1/chats':
            q = dict(urllib.parse.parse_qsl(query)); L = [dict(id=i, **c) for i, c in {1: A.chat, **more}.items()]
            if 'pinned' in q: L = [c for c in L if c.get('pinned', False) == (q['pinned'] == 'true')]
            if 'title' in q: L = [c for c in L if q['title'].lower() in c['title'].lower()]
            return s.reply(200, {'chats': L})
        if n in more: return s.reply(200, more[n], ETag=tag(more[n]))
        if path.startswith('/chats/'): return s.reply(301, {'moved to': '/v1' + s.path}, Location='/v1' + s.path)
        if path == '/files/notes.txt':
            e = tag(NOTES)
            if s.headers.get('If-None-Match') == e: s.send_response(304); s.send_header('ETag', e); s.send_header('Cache-Control', 'max-age=60'); s.end_headers(); return
            return s.reply(200, NOTES, 'text/plain', ETag=e, Cache_Control='max-age=60')
        if path == '/v1/messages': return s.wrong()
        return super().do_GET()

    def do_POST(s):
        if s.path == '/reset': A.chat.clear(); A.chat.update(START); more.clear(); top['n'] = 1; A.count['n'] = 0; return s.reply(204)
        if s.path == '/v1/chats':
            if not s.json_type(): return s.error(415, 'unsupported_media_type', 'send Content-Type: application/json')
            try: c = json.loads(s.raw)
            except ValueError: return s.error(400, 'bad_request', 'the body is not JSON')
            if not isinstance(c, dict) or not isinstance(c.get('title'), str): return s.error(400, 'bad_request', '"title" is missing')
            with A.lock: top['n'] += 1; n = top['n']; more[n] = c
            return s.reply(201, dict(id=n, **c), Location=f'/v1/chats/{n}', ETag=tag(c))
        if s.allowed() and s.allowed() != 'POST': return s.wrong()
        return super().do_POST()

    def change(s, whole):
        n = s.item()
        try: c = json.loads(s.raw); assert isinstance(c, dict)
        except (ValueError, AssertionError): return s.error(400, 'bad_request', 'the body is not JSON')
        with A.lock:
            old = more[n]; want = s.headers.get('If-Match')
            if want and want != tag(old): return s.error(412, 'changed_meanwhile', 'somebody else changed this chat since you read it', ETag=tag(old))
            new = c if whole else {**old, **c}
            if not isinstance(new.get('title'), str): return s.error(400, 'bad_request', '"title" is missing')
            more[n] = new; return s.reply(200, new, ETag=tag(new))
    def do_PUT(s):
        if s.item() == 1:                                                           # the world's own rules; it breaks off at a body that is not a title, so look first
            if s.headers.get('If-Match') == A.etag():
                try: assert isinstance(json.loads(s.raw)['title'], str)
                except ValueError: return s.error(400, 'bad_request', 'the body is not JSON')
                except (AssertionError, KeyError, TypeError): return s.error(400, 'bad_request', '"title" is missing')
            return super().do_PUT()
        return s.change(True) if s.item() in more else s.wrong()
    def do_PATCH(s): return s.change(False) if s.item() in more else s.wrong()
    def do_DELETE(s):
        if s.item() not in more: return s.wrong()
        more.pop(s.item()); return s.reply(204)
    def reply(s, status, body=b'', kind='application/json', **headers):
        if status == 204: s.send_response(204); [s.send_header(k.replace('_', '-'), v) for k, v in headers.items()]; return s.end_headers()   # 204 has no body and says no length
        return super().reply(status, body, kind, **headers)


if __name__ == '__main__': A.ThreadingHTTPServer(('0.0.0.0', 8000), Service).serve_forever()
