"""The stand-in for the model. It computes nothing: it waits, then sends its word pieces one by one, as lines of JSON.
state/model.json (World.model) says how long it waits and whether it breaks off or fails."""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
STATE = '/run/world/state/model.json'


class Model(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(s, f, *a): print(s.client_address[0], f % a, flush=True)
    def do_POST(s):
        s.rfile.read(int(s.headers.get('Content-Length', 0))); o = json.load(open(STATE))
        if o['fail']: return s.send_error(500, 'model out of memory')
        s.send_response(200); s.send_header('Content-Type', 'application/x-ndjson'); s.send_header('Transfer-Encoding', 'chunked'); s.end_headers()
        chunk = lambda b: (s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)), s.wfile.flush())
        start = time.monotonic()
        try:
            for i, piece in enumerate(o['pieces']):
                if o['stop_after'] is not None and i >= o['stop_after']: s.close_connection = True; print('broke off after', i, flush=True); return
                time.sleep(max(0, start + (o['first_ms'] + i * o['gap_ms']) / 1000 - time.monotonic())); chunk(json.dumps({'piece': piece}).encode() + b'\n')
            chunk(b'{"end": true}\n'); s.wfile.write(b'0\r\n\r\n')          # says that this was all: without it a reader cannot know
        except (BrokenPipeError, ConnectionResetError): print('the app hung up at piece', i, flush=True); s.close_connection = True


ThreadingHTTPServer.request_queue_size = 64
if __name__ == '__main__': ThreadingHTTPServer(('0.0.0.0', 9000), Model).serve_forever()
