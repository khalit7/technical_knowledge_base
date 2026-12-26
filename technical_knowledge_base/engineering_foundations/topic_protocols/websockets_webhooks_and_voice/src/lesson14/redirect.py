"""A stranger's server: a public address that sends every caller on to an address inside."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class Go(BaseHTTPRequestHandler):
    def do_POST(s): s.rfile.read(int(s.headers['Content-Length'])); s.send_response(302); s.send_header('Location', 'http://10.0.0.12:9000/generate'); s.end_headers()
    def log_message(s, *a): pass
ThreadingHTTPServer(('127.0.0.1', 8000), Go).serve_forever()
