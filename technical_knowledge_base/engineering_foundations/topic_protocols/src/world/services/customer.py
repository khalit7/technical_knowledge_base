"""The customer's server, https://customer.test/hook: it is told when an answer is finished. It believes a message only if the signature fits, the time is fresh, and it has not seen the number before."""
import base64, hashlib, hmac, json, time
from small_server import Small, run
SECRET, seen = b'demo-webhook-secret-not-real', set()


class Customer(Small):
    def do_POST(s):
        raw = s.raw(); id, t, sig = (s.headers.get('webhook-' + k, '') for k in ('id', 'timestamp', 'signature'))
        mine = 'v1,' + base64.b64encode(hmac.new(SECRET, f'{id}.{t}.'.encode() + raw, hashlib.sha256).digest()).decode()      # over the bytes as they came, before reading the JSON
        if not hmac.compare_digest(mine, sig): return s.reply(401, {'error': 'the signature does not fit'})
        if abs(time.time() - int(t)) > 300: return s.reply(401, {'error': 'older than five minutes'})
        if id in seen: return s.reply(200, {'ok': True, 'note': 'seen before, nothing done'})
        seen.add(id); print('believed:', id, json.loads(raw), flush=True); s.reply(200, {'ok': True})


if __name__ == '__main__': run('customer.test', Customer)
