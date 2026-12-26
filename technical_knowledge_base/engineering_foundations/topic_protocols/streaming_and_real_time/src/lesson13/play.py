"""plays the bytes that come on standard input (one JSON text) as an answer with text/event-stream, cut into parts of so many bytes: play.py <size>"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
DATA, SIZE = json.load(sys.stdin).encode(), int(sys.argv[1])


class Play(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(s, *a): pass
    def do_POST(s):
        s.rfile.read(int(s.headers['Content-Length'])); s.send_response(200); s.send_header('Content-Type', 'text/event-stream'); s.send_header('Transfer-Encoding', 'chunked'); s.end_headers()
        for i in range(0, len(DATA), SIZE): b = DATA[i:i + SIZE]; s.wfile.write(b'%x\r\n%s\r\n' % (len(b), b)); s.wfile.flush()
        s.wfile.write(b'0\r\n\r\n')


HTTPServer.allow_reuse_address = True; HTTPServer(('127.0.0.1', 80), Play).serve_forever()
