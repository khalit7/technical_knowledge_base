"""The world of this lesson: with World13() as w. The course's small internet (../../../src/world/netw.py) with two additions:
a second proxy (the "new proxy", 203.0.113.15) that a colleague puts in front of the service, and service.py in the place of the app."""
import os, sys
sys.path.insert(0, '/world')
import netw
from netw import *
H = os.path.dirname(os.path.realpath(__file__)); NEW = '203.0.113.15'
netw.COMPUTERS['new'] = [('service', NEW)]; netw.WHO[NEW] = 'new'
QUESTION = '{"question":"What colour is the sky?","stream":true}'
ASK = f"curl -sN http://chat.test/v1/messages --json '{QUESTION}'"
CONF = '''server {
  listen 80;
  location / {
    proxy_pass http://203.0.113.10;
    proxy_set_header Host chat.test;%s
  }
}'''


class World13(World):
    def __init__(s, **k): super().__init__('front', 'app', 'new', **k); s.app_note(); s.through(False)
    def start_app(s, **o):
        s.procs['app'] = p = s.spawn('app', [PY, H + '/service.py'], log=f'{RUN}/log/app.log'); s.wait('app', 8000, None, p, 'app')
    def app_note(s, ping=0, watch=False, stop=False, unbuffered=False):
        """switches of service.py: ping (seconds between comment lines in a silence, 0: none), stop (end the work when the reader is gone), watch (look for a closed connection every 0.1 s), unbuffered (send X-Accel-Buffering: no)"""
        json.dump(dict(ping=ping, watch=watch, stop=stop, unbuffered=unbuffered), open(f'{RUN}/state/service.json', 'w'))
    def start_new(s, more=''):
        """the new proxy: nginx with nothing set but where to pass requests on. more: extra lines"""
        d = f'{RUN}/new'; os.makedirs(d, exist_ok=True); extra = ''.join('\n    ' + l for l in more.split('\n') if l)
        open(d + '/nginx.conf', 'w').write(f'pid {d}/pid; error_log {d}/error.log warn; events {{}}\nhttp {{ access_log {d}/access.log;\n{CONF % extra}\n}}\n')
        if 'new' in s.procs: s.stop('new')
        s.procs['new'] = p = s.spawn('new', ['nginx', '-c', d + '/nginx.conf', '-g', 'daemon off;'], log=f'{RUN}/log/new.log'); s.wait('new', 80, None, p, 'new')
    def through(s, new=True):
        """chat.test now leads to the new proxy (or straight to the front proxy again); the resolver knows the new answer at once"""
        s.dns('chat.test', NEW if new else '203.0.113.10'); s.fresh()
    def fresh(s):
        """the state before every run: the resolver has the name, TCP remembers nothing about earlier connections"""
        s.resolver('flush_zone .'); s.run('resolver', 'dig @192.0.2.53 chat.test; dig @192.0.2.53 chat.test AAAA'); s.run('laptop', 'ip tcp_metrics flush all')
