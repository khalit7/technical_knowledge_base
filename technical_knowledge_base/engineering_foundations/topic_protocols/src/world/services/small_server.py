"""What the login server, the calendar and the customer's server share: a small HTTPS server on port 443 that prints one line per request."""
import json, ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl
import pki


class Small(BaseHTTPRequestHandler):
    protocol_version, server_version, sys_version = 'HTTP/1.1', 'world', ''
    def log_message(s, f, *a): print(f % a, flush=True)
    def reply(s, status, body=b'', kind='application/json', **headers):
        if not isinstance(body, bytes): body = json.dumps(body).encode() if kind == 'application/json' else body.encode()
        s.send_response(status); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(body)))
        for k, v in headers.items(): s.send_header(k.replace('_', '-'), v)
        s._headers_buffer.append(b'\r\n' + body); s.flush_headers()
    def raw(s): return s.rfile.read(int(s.headers.get('Content-Length', 0)))
    def form(s): return dict(parse_qsl(s.raw().decode()))


def run(host, handler):
    class TLS(ThreadingHTTPServer):
        daemon_threads = True
        def finish_request(s, sock, who):
            try: super().finish_request(ctx.wrap_socket(sock, server_side=True), who)
            except (ssl.SSLError, ConnectionError) as e: print('connection failed:', e, flush=True)
    ctx = pki.server_tls(host); TLS(('0.0.0.0', 443), handler).serve_forever()
