"""Two small key agents. tap: passes every message on to a real agent and writes down what was to be signed and the signature. replay: knows only a public half and answers every wish with one old signature."""
import base64, json, os, socket, struct, sys, threading
def rd(c):
    h = b''
    while len(h) < 4:
        d = c.recv(4 - len(h))
        if not d: return None
        h += d
    n = struct.unpack('>I', h)[0]; b = b''
    while len(b) < n: b += c.recv(n - len(b))
    return b
S = lambda b: struct.pack('>I', len(b)) + b
def take(b): n = struct.unpack('>I', b[:4])[0]; return b[4:4 + n], b[4 + n:]
mode, path = sys.argv[1:3]
if os.path.exists(path): os.unlink(path)
srv = socket.socket(socket.AF_UNIX); srv.bind(path); srv.listen(8)
def tap(c):
    up = socket.socket(socket.AF_UNIX); up.connect(sys.argv[3])
    while (m := rd(c)) is not None:
        up.sendall(S(m)); a = rd(up); c.sendall(S(a))
        if m[0] == 13:
            blob, r = take(m[1:]); data, r = take(r); sig, _ = take(a[1:])
            open(sys.argv[4], 'a').write(json.dumps(dict(blob=base64.b64encode(blob).decode(), data=base64.b64encode(data).decode(), sig=base64.b64encode(sig).decode())) + '\n')
def replay(c):
    old = json.loads(open(sys.argv[3]).readline()); blob, sig = (base64.b64decode(old[k]) for k in ('blob', 'sig'))
    while (m := rd(c)) is not None:
        c.sendall(S(b'\x0c' + struct.pack('>I', 1) + S(blob) + S(b'old')) if m[0] == 11 else S(b'\x0e' + S(sig)) if m[0] == 13 else S(b'\x05'))
while True: threading.Thread(target=dict(tap=tap, replay=replay)[mode], args=(srv.accept()[0],), daemon=True).start()
