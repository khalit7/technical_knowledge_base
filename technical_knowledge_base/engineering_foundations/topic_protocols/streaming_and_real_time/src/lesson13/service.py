"""The chat service of lesson 13: the world's app (../../../src/world/services/app.py), with switches that World13.app_note sets for the next question:
comment lines during a silence, and noticing that the reader has gone."""
import json, select, socket, sys, threading, time
import app as A
STATE = '/run/world/state/service.json'
now = lambda: f'{time.time() * 1000:.0f}'


class Written(A.Answer):
    """an answer whose writer can be told to stop"""
    def __init__(s, question): s.gone = False; super().__init__(question)
    def add(s, piece=None, end=None):
        if s.gone: raise ConnectionAbortedError('nobody wants this any more')       # ends write(): the connection to the model is closed
        super().add(piece, end)
    def write(s, question):
        import http.client; s.line = c = http.client.HTTPConnection('10.0.0.12', 9000, timeout=300)
        try:
            c.request('POST', '/generate', json.dumps({'question': question}), {'Content-Type': 'application/json'}); r = c.getresponse()
            for line in r:
                m = json.loads(line)
                if 'end' in m: return s.add(end='done')
                s.add(m['piece'])
            s.add(end='error: the model broke off')
        except Exception as e:
            if not s.gone: A.Answer.add(s, end=f'error: {type(e).__name__}')
        finally: c.close()
    def stop(s):
        s.gone = True
        try: s.line.sock.shutdown(socket.SHUT_RDWR)
        except (OSError, AttributeError): pass
A.Answer = Written


class Service(A.App):
    def events(s, a, after=0):
        o = json.load(open(STATE)); s.send_response(200); s.send_header('Content-Type', 'text/event-stream'); s.send_header('Cache-Control', 'no-store'); s.send_header('Transfer-Encoding', 'chunked')
        if o['unbuffered']: s.send_header('X-Accel-Buffering', 'no')
        s.end_headers()
        def chunk(t): b = t.encode(); s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)); s.wfile.flush()
        def closed():
            r, _, _ = select.select([s.connection], [], [], 0)
            return bool(r) and s.connection.recv(1, socket.MSG_PEEK) == b''
        try:
            quiet = time.monotonic()
            while True:
                with a.new:
                    a.new.wait_for(lambda: len(a.pieces) > after or a.end, timeout=.1)
                    new, end = a.pieces[after:], a.end
                for p in new: after += 1; chunk(f'id: {a.id}/{after}\nevent: piece\ndata: {json.dumps({"text": p})}\n\n'); quiet = time.monotonic()
                if end and after == len(a.pieces): break
                if o['ping'] and time.monotonic() - quiet >= o['ping']: chunk(': still working\n\n'); quiet = time.monotonic()
                if o['watch'] and closed(): raise BrokenPipeError
            chunk(f'event: done\ndata: {json.dumps({"pieces": len(a.pieces)})}\n\n' if a.end == 'done' else f'event: error\ndata: {json.dumps({"message": a.end})}\n\n'); s.wfile.write(b'0\r\n\r\n')
        except (BrokenPipeError, ConnectionResetError):
            print(now(), 'the reader is gone,', len(a.pieces), 'pieces written', flush=True); s.close_connection = True
            if o['stop']: a.stop()


A.ThreadingHTTPServer(('0.0.0.0', 8000), Service).serve_forever()
