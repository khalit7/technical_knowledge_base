"""Prints each POST as it arrives and answers 200, or the status given."""
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
STATUS = 200
class Show(BaseHTTPRequestHandler):
    def do_POST(s): print(s.requestline + chr(10) + str(s.headers).strip() + chr(10) * 2 + s.rfile.read(int(s.headers['Content-Length'])).decode(), flush=True); s.send_response(STATUS); s.end_headers()
    def log_message(s, *a): pass
ThreadingHTTPServer(('127.0.0.1', 8000), Show).serve_forever()
