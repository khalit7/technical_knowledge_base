"""The world of this lesson: with World14() as w. The course's small internet (../../../src/world/netw.py), with service.py and live.py on the app's computer, and on the customer's server nginx, which does the encryption, before a receiver of ours."""
import os, sys
sys.path.insert(0, '/world')
from netw import *
import nginx_conf
H = os.path.dirname(os.path.realpath(__file__))
class World14(World):
    def __init__(s, **k): s.jobs_state(); super().__init__('front', 'app', 'customer', **k)
    def jobs_state(s, **o): os.makedirs(f'{RUN}/state', exist_ok=True); json.dump(dict(dict(seconds=1, limit=5, waits=[5, 10, 20], started=False, safe=False), **o), open(f'{RUN}/state/jobs.json', 'w'))
    def start_app(s): s.program('app', 'service.py', 8000); s.program('app', 'live.py', 8001)
    def program(s, c, script, port, text=None, name=None):
        name = name or script[:-3]; d = f'{RUN}/{name}'; os.makedirs(d, exist_ok=True); f = f'{H}/{script}'
        if text: f = f'{d}/{script}'; open(f, 'w').write(text)
        if name in s.procs: s.stop(name)
        os.environ['PYTHONPATH'] = H; e = dict(s.env(), PYTHONPATH=H + ':/world:/world/services'); s.procs[name] = p = subprocess.Popen(s.cmd(c, [PY, f]), cwd=d, stdout=open(f'{RUN}/log/{name}.log', 'w'), stderr=subprocess.STDOUT, env=e, start_new_session=True); s.wait(c, port, None, p, name)
    def start_customer(s):
        d = f'{RUN}/customer'; os.makedirs(d, exist_ok=True)
        open(d + '/nginx.conf', 'w').write(f'pid {d}/pid; error_log {d}/error.log crit; events {{}}\nhttp {{ access_log off; server {{ listen 443 ssl; server_name customer.test; ssl_certificate {RUN}/pki/customer.test.pem; ssl_certificate_key {RUN}/pki/customer.test.key; location / {{ proxy_pass http://127.0.0.1:8000; }} }} }}\n')
        s.procs['customer nginx'] = p = s.spawn('customer', ['nginx', '-c', d + '/nginx.conf', '-g', 'daemon off;'], log=f'{RUN}/log/cn.log'); s.wait('customer', 443, None, p)
    def fresh(s): s.resolver('flush_zone .'); s.run('resolver', 'dig @192.0.2.53 chat.test; dig @192.0.2.53 chat.test AAAA'); s.run('laptop', 'ip tcp_metrics flush all')
    def front(s, upgrade=True):
        t = nginx_conf.text(RUN)
        if not upgrade: t = re.sub(r'.*(Connection \$connection_up|Upgrade \$http_upgrade).*\n', '', t)
        s.stop('nginx'); open(f'{RUN}/state/nginx.conf', 'w').write(t); s.procs['nginx'] = p = s.spawn('front', ['nginx', '-c', f'{RUN}/state/nginx.conf', '-g', 'daemon off;'], log=f'{RUN}/log/nginx.log'); s.wait('front', 443, None, p, 'nginx')
