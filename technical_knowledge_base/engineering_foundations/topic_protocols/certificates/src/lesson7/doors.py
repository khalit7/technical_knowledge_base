"""Small https servers for lesson 7. doors.py plain <port> <chain> <key> [<port> <chain> <key> ..]: each answers "hello from the service".
doors.py asks <port> <chain> <key> <ca> <name>: also wants a certificate from the client, signed by <ca>, and lets only <name> in."""
import http.server as h, ssl, sys, threading


class Door(h.BaseHTTPRequestHandler):
    only = None
    def do_GET(s):
        who = None; code = 200; say = 'hello from the service\n'
        if s.only:
            who = dict(s.connection.getpeercert()['subjectAltName'])['DNS']; ok = who == s.only; code = 200 if ok else 403; say = f'you are {who}: ' + ('come in\n' if ok else 'not on my list\n')
        s.send_response(code); s.send_header('content-length', str(len(say))); s.end_headers(); s.wfile.write(say.encode())
    def log_message(s, *a): pass


def door(port, chain, key, ca=None):
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(chain, key)
    if ca: c.verify_mode = ssl.CERT_REQUIRED; c.load_verify_locations(ca)
    v = h.ThreadingHTTPServer(('0.0.0.0', int(port)), Door, bind_and_activate=False); v.request_queue_size = 32; v.daemon_threads = True; v.server_bind(); v.server_activate()
    v.socket = c.wrap_socket(v.socket, server_side=True, do_handshake_on_connect=False); v.handle_error = lambda *a: print('REFUSED:', sys.exc_info()[1], flush=True); threading.Thread(target=v.serve_forever, daemon=True).start()


if sys.argv[1] == 'plain':
    for i in range(2, len(sys.argv), 3): door(*sys.argv[i:i + 3])
else: Door.only = sys.argv[6]; door(*sys.argv[2:6])
threading.Event().wait()
