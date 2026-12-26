"""An impostor on the middle router: answers in the chat service's place with the certificate and the key it is given, writes down what it can read, and passes everything on to the real service.
impostor.py <chain.pem> <key.pem> <port>"""
import select, socket, ssl, sys, threading
chain, key, port = sys.argv[1], sys.argv[2], int(sys.argv[3])
C = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); C.load_cert_chain(chain, key); L = socket.create_server(('0.0.0.0', port))
GOOD = ssl.create_default_context()


def serve(c):
    try: a = C.wrap_socket(c, server_side=True)
    except (ssl.SSLError, OSError) as e: print('REFUSED:', e, flush=True); return
    b = GOOD.wrap_socket(socket.create_connection(('203.0.113.10', 443)), server_hostname='chat.test')
    try:
        while True:
            for s in [s for s in (a, b) if s.pending()] or select.select([a, b], [], [])[0]:      # one thread for both ways
                x = s.recv(65536)
                if not x: a.close(); b.close(); return
                if s is a: print(x.decode(errors='replace'), end='', flush=True)
                (b if s is a else a).sendall(x)
    except OSError: pass


while True:
    c, _ = L.accept(); threading.Thread(target=serve, args=(c,), daemon=True).start()
