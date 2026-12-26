"""The chat service of lesson 14: jobs that report back. POST /v1/jobs {"question", "webhook"} answers 202; GET /v1/jobs/<id> gives the state; a sender calls the webhook, signed, and tries again.
jobs.json (world14.py): seconds a job takes, limit of one try, waits between tries, started (also tell when it starts), safe (refuse addresses inside)."""
import base64, hashlib, hmac, ipaddress, json, socket, sys, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, '/world/services')
SECRET = 'whsec_demo/webhook/secret/not/a/real/one/1'; jobs, conf = {}, lambda: json.load(open('/run/world/state/jobs.json')); say = lambda *a: print(f'{time.time() % 3600:7.1f} s ', *a, flush=True)
INSIDE = [ipaddress.ip_network(n) for n in ('10.0.0.0/8', '127.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', '169.254.0.0/16', '0.0.0.0/8', '::1/128', 'fc00::/7', 'fe80::/10', '::ffff:0:0/96')]

def signed(number, body, secret=SECRET, now=None):
    t = str(int(now or time.time())); mark = hmac.new(base64.b64decode(secret.removeprefix('whsec_')), f'{number}.{t}.'.encode() + body, hashlib.sha256).digest()
    return {'Content-Type': 'application/json', 'webhook-id': number, 'webhook-timestamp': t, 'webhook-signature': 'v1,' + base64.b64encode(mark).decode()}

def tell(address, number, news):
    body, c = json.dumps(news, separators=(',', ':')).encode(), conf()
    for k, wait in enumerate([0] + c['waits'], 1):
        time.sleep(wait); say(f'try {k} of {number}')
        try:
            r = urllib.request.urlopen(urllib.request.Request(address, body, signed(number, body)), timeout=c['limit']); return say(f'try {k} of {number}: {r.status}')
        except Exception as e: say(f'try {k} of {number}: {e}')
    say(number, 'given up')

def inside(address):
    host = urllib.parse.urlsplit(address).hostname
    return any(ipaddress.ip_address(a[4][0]) in n for a in socket.getaddrinfo(host, None) for n in INSIDE)

class Jobs(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(s, *a): pass
    def reply(s, status, o, **h):
        b = json.dumps(o).encode(); s.send_response(status); s.send_header('Content-Type', 'application/json'); s.send_header('Content-Length', str(len(b)))
        for k, v in h.items(): s.send_header(k, v)
        s._headers_buffer.append(b'\r\n' + b); s.flush_headers()
    def do_GET(s): j = jobs.get(s.path.rsplit('/', 1)[1]); s.reply(200, j) if j else s.reply(404, {'error': 'no such job'})
    def do_POST(s):
        q, c = json.loads(s.rfile.read(int(s.headers['Content-Length']))), conf()
        if c['safe'] and inside(q['webhook']): return s.reply(400, {'error': 'this webhook address is inside our own network'})
        k = len(jobs) + 1; job = f'job_{k}'; jobs[job] = {'job': job, 'status': 'working'}
        def go():
            if c['started']: threading.Thread(target=tell, args=(q['webhook'], f'evt_{k}a', {'type': 'job.started', 'job': job})).start()
            time.sleep(c['seconds']); jobs[job].update(status='done', answer='The sky is blue.')
            tell(q['webhook'], f'evt_{k}', {'type': 'job.finished', 'job': job, 'answer': 'The sky is blue.'})
        threading.Thread(target=go, daemon=True).start(); s.reply(202, jobs[job], Location=f'/v1/jobs/{job}')

if __name__ == '__main__': ThreadingHTTPServer(('0.0.0.0', 8000), Jobs).serve_forever()
