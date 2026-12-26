"""The stand-in for a notebook: a small web server that shows one page.  notebook.py [ADDRESS PORT TEXT [password]]   or   notebook.py /path/to/socket - TEXT
It writes down who asked. A real notebook (Jupyter) has a password of its own, called a token; here it is the word after ?token=."""
import http.server, os, socketserver, sys
where, port, text = sys.argv[1:4] or ('127.0.0.1', 8888, 'the notebook of the cluster machine'); word = sys.argv[4] if len(sys.argv) > 4 else None
class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        ok = word is None or s.path.endswith('token=' + word); b = ((text if ok else 'password needed') + '\n').encode()
        s.send_response(200 if ok else 403); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
        print('asked by', '%s port %s' % s.client_address if s.client_address else 'the socket', '-', s.path.split('?')[0], '-', 200 if ok else 403, flush=True)
    def log_message(s, *a): pass
if where.startswith('/'):
    class U(socketserver.ThreadingMixIn, socketserver.UnixStreamServer): pass
    if os.path.exists(where): os.remove(where)
    srv = U(where, Page)
else: srv = http.server.ThreadingHTTPServer((where, int(port)), Page)
print('listening at', where, port, flush=True); srv.serve_forever()
