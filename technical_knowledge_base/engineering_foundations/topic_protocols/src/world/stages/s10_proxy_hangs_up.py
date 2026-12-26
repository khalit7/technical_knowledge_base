"""Lesson 10: an answer that needs 90 seconds behind a proxy that waits 60 (the world's own nginx, its usual setting). Takes about 90 s. Then streaming, a timeout of one's own, and a retry."""
from netw import *
from by_hand import BODY
if __name__ == '__main__':
    head(10, 'the proxy hangs up')
    with World('front', 'app') as w:
        ask = f"curl -s -w 'status %{{http_code}} after %{{time_total}} s\\n' https://chat.test/v1/messages --json '{BODY}'"; stream = ask.replace('?"}', '?","stream":true}').replace('curl -s', 'curl -sN')
        w.model(first_ms=90_000); w.show('laptop', ask, timeout=120); print('log of the proxy:', open(RUN + '/log/nginx_error.log').read().split(': *')[-1].strip()[:230])
        print('\n-- the proxy now waits 3 s; five pieces, one every 2 s: 10 s in all'); w.start_front(read_timeout=3); w.model(first_ms=2000, gap_ms=2000); w.show('laptop', ask); w.show('laptop', stream)
        print('\n-- the laptop itself waits 1 s'); w.show('laptop', ask.replace('curl -s', 'curl -sS --max-time 1'))
        print('\n-- the app is away for 4 s; curl tries again'); w.stop('app'); import threading; w.model(); threading.Timer(4, w.start_app).start()
        w.show('laptop', ask.replace('curl -s', 'curl --no-progress-meter --retry 5 -o /dev/null')); time.sleep(1); print('the proxy saw:'); print(''.join('  ' + l for l in open(RUN + '/log/nginx_access.log').readlines()[-5:]))
