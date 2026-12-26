"""Runs on the laptop: sends every combination that the live box offers and notes the answer (box.py starts it). The delay is 0 here, so half a second of silence means that the server waits for more."""
import json, re, socket, sys, threading
SPEC = json.load(open(sys.argv[1]))
def request(m, p, kind, body, end, match):
    """the same rules as in ../parts/52_js_h8_box.js"""
    b, L = SPEC['bodies'][body], [f'{m} {p} HTTP/1.1', 'Host: chat.test']
    if match != 'no': L.append('If-Match: ' + SPEC['match'][match])
    if b:
        L.append('Content-Type: ' + SPEC['kinds'][kind])
        if end != 'none': L.append(f'Content-Length: {len(b) + {"right": 0, "short": -8, "long": 2, "open": 0}[end]}')
    return '\r\n'.join(L) + '\r\n' + ('' if end == 'open' else '\r\n') + b
def combos():
    for m in SPEC['methods']:
        for p in SPEC['paths']:
            for match in (SPEC['match'] if m == 'PUT' else ['no']):
                for body in SPEC['bodies']:
                    for kind in (SPEC['kinds'] if body != 'none' else ['json']):
                        for end in (SPEC['ends'] if body != 'none' else ['right', 'open']): yield m, p, kind, body, end, match
def ask(text, quiet=.6):
    s = socket.create_connection(('203.0.113.10', 80)); s.sendall(text.encode()); s.settimeout(quiet); b = b''
    try:
        while True:
            h, x, rest = b.partition(b'\r\n\r\n'); n = re.search(rb'Content-Length: (\d+)', h)
            if x and (not n or len(rest) >= int(n[1])): s.settimeout(.03)                      # one whole answer is there: is there a second one?
            d = s.recv(65536)
            if not d: break
            b += d
    except TimeoutError: pass
    s.close(); return b.decode()
def answers(t):
    out = []
    while t:
        h, _, t = t.partition('\r\n\r\n'); n = re.search(r'Content-Length: (\d+)', h); n = int(n[1]) if n else 0; L = h.split('\r\n')
        out.append([L[0]] + [x for x in L[1:] if x.split(':')[0] in ('Content-Type', 'Location', 'Allow', 'ETag', 'Content-Length')] + ['', t[:n]]); t = t[n:]
    return out
all_, res = list(combos()), {}
def reset():
    ask('POST /reset HTTP/1.1\r\nHost: chat.test\r\n\r\n'); b = json.dumps(SPEC['chat2'])
    r = ask(f'POST /v1/chats HTTP/1.1\r\nHost: chat.test\r\nContent-Type: application/json\r\nContent-Length: {len(b)}\r\n\r\n{b}'); assert ' 201 ' in r and SPEC['match']['yes'] in r, r
reset()
wait = [c for c in all_ if c[4] in ('open', 'long')]; T = []
gate = threading.Semaphore(24)
def one(c):
    with gate: res['|'.join(c)] = answers(ask(request(*c)))
T = [threading.Thread(target=one, args=(c,)) for c in wait]; [t.start() for t in T]; [t.join() for t in T]
assert not any(v for k, v in res.items() if '|text|open|' not in k)     # words without a colon where a header is expected: the server refuses at once
for c in all_:
    if c[4] not in ('open', 'long'): reset(); res['|'.join(c)] = answers(ask(request(*c)))
print(json.dumps(res))
