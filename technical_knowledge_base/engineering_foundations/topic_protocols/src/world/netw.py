"""netw: the course's small internet, all in one container. Every computer is a network namespace with a fixed address (README.md).
    with World('front', 'app', 'model') as w:                     # home, the long line and the name servers are always there
        cap = w.capture('laptop')
        w.show('laptop', 'curl -s https://chat.test/health')       # prints the command and its output
        rows = cap.stop(); print_rows(rows); print(count(rows))
Times are milliseconds. "One way" is 40 ms on the long line between the two routers; a trip is there and back, 80 ms."""
import json, os, re, shlex, signal, struct, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), 'services'))
HERE = os.path.dirname(os.path.realpath(__file__))
RUN = '/run/world'
PY = '/opt/venv/bin/python'
ONE_WAY, TRIP = 40, 80
# computer: [(network, address)..]; the networks are switches without an address of their own
NETS = {'home': '192.168.1.0/24', 'line': '198.51.100.0/24', 'names': '192.0.2.0/24', 'service': '203.0.113.0/24', 'inside': '10.0.0.0/24'}
COMPUTERS = {
    'laptop':    [('home', '192.168.1.20')],
    'router':    [('home', '192.168.1.1'), ('line', '198.51.100.7')],
    'middle':    [('line', '198.51.100.1'), ('names', '192.0.2.1'), ('service', '203.0.113.1')],
    'resolver':  [('names', '192.0.2.53')],
    'authority': [('names', '192.0.2.10'), ('names', '192.0.2.20'), ('names', '192.0.2.30')],
    'front':     [('service', '203.0.113.10'), ('service', '203.0.113.77'), ('inside', '10.0.0.10')],
    'app':       [('inside', '10.0.0.11'), ('service', '203.0.113.11')],
    'model':     [('inside', '10.0.0.12')],
    'model2':    [('inside', '10.0.0.13')],
    'model3':    [('inside', '10.0.0.14')],
    'login':     [('service', '203.0.113.20')],
    'tools':     [('service', '203.0.113.30')],
    'calendar':  [('service', '203.0.113.31')],
    'painter':   [('service', '203.0.113.32')],
    'jump':      [('service', '203.0.113.40'), ('inside', '10.0.0.40')],
    'cluster':   [('inside', '10.0.0.50')],
    'customer':  [('service', '203.0.113.60')],
}
WHO = {a: c for c, L in COMPUTERS.items() for _, a in L}
WHO.update({'192.0.2.10': 'root server', '192.0.2.20': 'test server', '192.0.2.30': 'chat.test server'})
ALWAYS = ['laptop', 'router', 'middle', 'resolver', 'authority']
GATE = {'home': '192.168.1.1', 'names': '192.0.2.1', 'service': '203.0.113.1'}


def sh(c, **k):
    p = subprocess.run(c, shell=isinstance(c, str), text=True, capture_output=True, **k)
    if p.returncode: raise SystemExit(f'failed: {c}\n{p.stderr}')
    return p.stdout


def short_tokens(t):
    """a signed token is shown by its first letters only"""
    return re.sub(r'(eyJ[\w-]{9})[\w-]*\.[\w-]+\.[\w-]*', r'\1...', t)


def home_rules(idle):
    """the home router: address translation, nothing new from outside, and a memory of open connections that lasts `idle` seconds"""
    return f'''nft -f - <<'X'
table ip home {{
  ct timeout idle {{
    protocol tcp
    policy = {{ established : {idle}s }}
  }}
  chain out {{
    type nat hook postrouting priority srcnat
    oifname "line" masquerade
  }}
  chain through {{
    type filter hook forward priority filter
    ct state new tcp flags & (syn|ack) == syn ct timeout set "idle"
    ct state new iifname "line" drop
    ct state new tcp flags & (syn|rst) == 0x0 counter drop
    ct state invalid drop
  }}
}}
X'''



class Out:
    """What a command left behind: .out, .err, .code, .ms"""
    def __init__(s, p, ms): s.out, s.err, s.code, s.ms = p.stdout, p.stderr, p.returncode, ms
    def __str__(s): return (s.out + s.err).rstrip()


class World:
    def __init__(s, *parts, delay=ONE_WAY):
        s.pid, s.procs, s.caps, s.hold = {}, {}, [], []
        for d in ('log', 'pcap', 'state', 'pki'): os.makedirs(f'{RUN}/{d}', exist_ok=True)
        import pki; pki.make(f'{RUN}/pki')
        open('/etc/resolv.conf', 'w').write('nameserver 192.0.2.53\noptions timeout:2 attempts:2\n')
        s._wire([c for c in COMPUTERS if c in ALWAYS or c in parts or (c == 'model' and 'app' in parts)])
        s.delay(delay)
        s.model(); s.app_state()
        s.serve('authority', 'dns_authority.py', udp=53); s.start_resolver()
        s.run('resolver', 'dig @192.0.2.53 . NS')                  # it knows its root server before the story starts
        for c in parts:
            if hasattr(s, 'start_' + c): getattr(s, 'start_' + c)()
        if 'app' in parts and 'model' not in parts: s.start_model()

    # ---- cables
    def _ns(s, name):
        p = subprocess.Popen(['unshare', '-n', '-u', 'sleep', 'infinity']); s.hold.append(p)
        for _ in range(200):
            if os.readlink(f'/proc/{p.pid}/ns/net') != os.readlink('/proc/self/ns/net') and os.readlink(f'/proc/{p.pid}/ns/uts') != os.readlink('/proc/self/ns/uts'): break
            time.sleep(.005)
        s.pid[name] = p.pid; s._in(name, f'hostname {name}; ip link set lo up')

    def _in(s, c, script): return sh(['nsenter', '-t', str(s.pid[c]), '-n', '-u', 'sh', '-ec', script])

    def _wire(s, names):
        s._ns('switch'); s._in('switch', ''.join(f'ip link add {n} type bridge; ip link set {n} addrgenmode none up;' for n in NETS))
        for i, c in enumerate(names):
            s._ns(c); done = {}
            for net, addr in COMPUTERS[c]:
                if net not in done:
                    dev = done[net] = net if len({n for n, _ in COMPUTERS[c]}) > 1 else 'eth0'
                    tmp = f'v{i}{net[:2]}'; port = f'{c[:9]}-{net[:4]}'
                    sh(f'ip link add {tmp} type veth peer name {port}; ip link set {tmp} netns {s.pid[c]}; ip link set {port} netns {s.pid["switch"]}')
                    s._in(c, f'ip link set {tmp} name {dev}; ip link set {dev} addrgenmode none; ethtool -K {dev} tso off gso off gro off tx off >/dev/null; ip link set {dev} up')
                    s._in('switch', f'ip link set {port} master {net} addrgenmode none; ethtool -K {port} tso off gso off gro off tx off >/dev/null; ip link set {port} up')
                s._in(c, f'ip addr add {addr}/24 dev {done[net]}')
            for net in done:
                if net in GATE and c not in ('router', 'middle'): s._in(c, f'ip route replace default via {GATE[net]} initcwnd 10 congctl cubic')
        s._in('router', 'ip route add default via 198.51.100.1')
        # neighbours know each other's hardware address from the start, so that no question about it (ARP) costs a trip or, when it gets lost, a second
        near = {}
        for c in names:
            for net, addr in COMPUTERS[c]: near.setdefault(net, []).append((c, addr, net if len({n for n, _ in COMPUTERS[c]}) > 1 else 'eth0'))
        mac = {(c, d): s._in(c, f"ip -br link show dev {d} | awk '{{print $3}}'").strip() for L in near.values() for c, _, d in L}
        for L in near.values():
            for c, dev in {(c, d) for c, _, d in L}: s._in(c, ''.join(f'ip neigh replace {a} lladdr {mac[o, d]} dev {dev} nud permanent;' for o, a, d in L if o != c) or 'true')
        s._in('router', home_rules(7200))
        s._in('middle', '''nft -f - <<'X'
table ip mid {
  chain switches {
  }
  chain through {
    type filter hook forward priority filter
    ip daddr 10.0.0.0/8 drop
    jump switches
  }
}
X''')
        s.wired = names

    # ---- running things
    def cmd(s, c, command): return ['nsenter', '-t', str(s.pid[c]), '-n', '-u', '--'] + (['sh', '-c', command] if isinstance(command, str) else list(command))

    def env(s): return dict(os.environ, SSL_CERT_FILE='/etc/ssl/certs/ca-certificates.crt', PYTHONPATH=f'{HERE}:{HERE}/services', PYTHONWARNINGS='ignore', GRPC_VERBOSITY='ERROR')

    def run(s, c, command, timeout=60, stdin=None):
        t = time.perf_counter(); p = subprocess.run(s.cmd(c, command), text=True, errors='replace', capture_output=True, timeout=timeout, env=s.env(), input=stdin)
        return Out(p, (time.perf_counter() - t) * 1000)

    def show(s, c, command, timeout=60, stdin=None, label=None):
        o = s.run(c, command, timeout, stdin); print(f'{c}$ {label or (command if isinstance(command, str) else shlex.join(command))}'); print(short_tokens(str(o))); print(f'[exit code {o.code}]' if o.code else ''); return o

    def spawn(s, c, command, log=None, stdin=None):
        return subprocess.Popen(s.cmd(c, command), stdout=open(log, 'w') if log else subprocess.PIPE, stderr=subprocess.STDOUT if log else subprocess.PIPE, stdin=stdin, text=True, env=s.env(), start_new_session=True)

    def serve(s, c, script, *args, tcp=None, udp=None, name=None):
        """starts one of services/ on a computer and waits until its port is open"""
        name = name or script.split('.')[0].split(' ')[0] + ('' if c in ('app', 'model') or script.startswith('dns') else '@' + c)
        s.procs[name] = p = s.spawn(c, [PY, f'{HERE}/services/{script}', *map(str, args)], log=f'{RUN}/log/{name}.log'); s.wait(c, tcp, udp, p, name); return p

    def wait(s, c, tcp=None, udp=None, p=None, name=''):
        for _ in range(400):
            o = s._in(c, 'ss -Hltn; echo; ss -Hlun').split('\n\n') if tcp or udp else ['', '']
            if (not tcp or f':{tcp} ' in o[0]) and (not udp or f':{udp} ' in o[-1]): return
            if p and p.poll() is not None: break
            time.sleep(.03)
        raise SystemExit(f'{name or c} did not start: ' + (open(f'{RUN}/log/{name}.log').read()[-1500:] if name else ''))

    def stop(s, name):
        p = s.procs.pop(name); os.killpg(p.pid, signal.SIGTERM)
        try: p.wait(5)
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait()

    def log(s, name): return open(f'{RUN}/log/{name}.log').read()

    # ---- the services
    def start_resolver(s):
        import unbound_conf as u
        open(f'{RUN}/state/unbound.conf', 'w').write(u.text(RUN)); open(f'{RUN}/state/root.hints', 'w').write(u.HINTS)
        s.procs['resolver'] = p = s.spawn('resolver', ['unbound', '-d', '-c', f'{RUN}/state/unbound.conf'], log=f'{RUN}/log/resolver.log'); s.wait('resolver', None, 53, p, 'resolver')
    def resolver(s, command):
        """a word to the resolver: 'dump_cache', 'flush_zone .' (forget everything), 'flush chat.test'"""
        return s.run('resolver', f'unbound-control -c {RUN}/state/unbound.conf {command}').out
    def start_model(s): s.serve('model', 'model.py', tcp=9000)
    def start_app(s): s.serve('app', 'app.py', tcp=8000)
    def start_login(s): s.serve('login', 'login.py', tcp=443)
    def start_customer(s): s.serve('customer', 'customer.py', tcp=443)
    def start_live(s): s.serve('app', 'live.py', tcp=8001)
    def start_tools(s, mode='http'): s.serve('tools', 'tools_server.py', mode, tcp=443)
    def start_painter(s): s.serve('painter', 'painter.py', tcp=443)
    def start_calendar(s): s.serve('calendar', 'calendar_api.py', tcp=443)
    def start_front(s, **conf):
        """nginx; conf: cert='good'|'expired'|'wrong_name'|'incomplete'|'unknown', read_timeout=60, buffering=False, http2=True"""
        import nginx_conf
        open(f'{RUN}/state/nginx.conf', 'w').write(nginx_conf.text(RUN, **conf))
        if 'nginx' in s.procs: s.stop('nginx')
        s.procs['nginx'] = p = s.spawn('front', ['nginx', '-c', f'{RUN}/state/nginx.conf', '-g', 'daemon off;'], log=f'{RUN}/log/nginx.log'); s.wait('front', 443, None, p, 'nginx')

    def model(s, **o):
        """what the model stand-in does from the next question on: first_ms, gap_ms, stop_after (pieces, then it breaks off), fail (True: status 500), pieces"""
        json.dump(dict(dict(first_ms=200, gap_ms=50, stop_after=None, fail=False, pieces=['The', ' sky', ' is', ' blue', '.']), **o), open(f'{RUN}/state/model.json', 'w'))
    def app_state(s, **o):
        """switches of the app: limit (questions per minute, then 429), slow_ms (how late its answers are)"""
        json.dump(dict(dict(limit=None, slow_ms=0), **o), open(f'{RUN}/state/app.json', 'w'))
    def dns(s, name='chat.test', address='203.0.113.77', ttl=60):
        """changes the answer at the chat.test server; the resolver keeps its old one until the time runs out"""
        f = f'{RUN}/state/dns.json'; d = json.load(open(f)) if os.path.exists(f) else {}; d[name] = [address, ttl]; json.dump(d, open(f, 'w'))

    # ---- switches of the network. Up: from the laptop to the service. Down: back.
    def delay(s, ms, rate=None, loss=None, seed=7, limit=20000):
        """one way, on the long line; rate such as '20mbit' and random loss in percent on the way down"""
        s._in('router', f'tc qdisc replace dev line root netem delay {ms}ms limit {limit}')
        s._in('middle', f'tc qdisc replace dev line root netem delay {ms}ms limit {limit}' + (f' rate {rate}' if rate else '') + (f' loss random {loss}% seed {seed}' if loss else ''))
        for dev, c in (('authority-name', 'switch'), ('eth0', 'authority')): s._in(c, f'tc qdisc replace dev {dev} root netem delay 10ms')
    def _rule(s, r): s._in('middle', f"nft 'add rule ip mid switches {r}'")
    def drop_nth(s, n, way='down', port=443, proto='tcp', at_least=100):
        """loses exactly one packet, the n-th (from 1) that way with that port and at least that many bytes"""
        s._rule(f'iifname "{"service" if way == "down" else "line"}" {proto} {"sport" if way == "down" else "dport"} {port} meta length >= {at_least} numgen inc mod 1000000000 {n - 1} counter drop')
    def silent(s, address='203.0.113.10', port=443): s._rule(f'ip daddr {address} tcp dport {port} counter drop')
    def refuse(s, address='203.0.113.10', port=443): s._rule(f'ip daddr {address} tcp dport {port} reject with tcp reset')
    def cut(s): s._rule('counter drop')
    def mend(s): s._in('middle', 'nft flush chain ip mid switches')
    def dropped(s): return sum(int(l.split('packets ')[1].split()[0]) for l in s._in('middle', 'nft list chain ip mid switches').splitlines() if 'counter packets' in l and 'drop' in l)
    def forget(s): return s.run('router', 'conntrack -F').err.strip()
    def nat_idle(s, seconds): s._in('router', 'nft delete table ip home; ' + home_rules(seconds))
    def nat_table(s): return s.run('router', 'conntrack -L').out
    def small_line(s, mtu=1300, tell=True):
        """the long line takes only packets up to mtu bytes; tell=False: the routers do not say so"""
        s._in('middle', f'ip link set line mtu {mtu}'); s._in('router', f'ip link set line mtu {mtu}')
        if not tell:
            for c in ('middle', 'router'): s._in(c, 'nft add table ip hush; nft "add chain ip hush o { type filter hook output priority 0; }"; nft add rule ip hush o icmp type destination-unreachable counter drop')

    # ---- looking at the wire
    def capture(s, c='laptop', dev=None, filt='not arp'):
        f = f'{RUN}/pcap/{c}{len(s.caps)}.pcap'; dev = dev or ('eth0' if len({n for n, _ in COMPUTERS[c]}) == 1 else 'line' if c == 'router' else COMPUTERS[c][0][0])
        p = subprocess.Popen(s.cmd(c, ['tcpdump', '-i', dev, '--immediate-mode', '-U', '-s', '0', '-w', f, filt]), stderr=subprocess.PIPE, text=True)
        p.stderr.readline(); s.caps.append(p); return Capture(p, f)

    def close(s):
        for p in s.caps:
            if p.poll() is None: p.terminate()
        for n in list(s.procs): s.stop(n)
        for p in s.hold: p.kill()
        for p in s.hold: p.wait()
    def __enter__(s): return s
    def __exit__(s, *a): s.close()


class Capture:
    def __init__(s, p, f): s.p, s.f = p, f
    def stop(s, wait=.15):
        time.sleep(wait); s.p.send_signal(signal.SIGINT); s.p.wait(); return read_pcap(s.f)


# ---- a small reader of captures: Ethernet, IP, TCP, UDP, ICMP and the first bytes of DNS, TLS, HTTP, SSH and QUIC
HAND = {1: 'ClientHello', 2: 'ServerHello', 4: 'NewSessionTicket', 11: 'Certificate', 12: 'ServerKeyExchange', 14: 'ServerHelloDone', 16: 'ClientKeyExchange'}
RECORD = {20: 'ChangeCipherSpec', 21: 'alert', 22: 'handshake', 23: 'encrypted'}
METHODS = (b'GET ', b'POST ', b'PUT ', b'DELETE ', b'HEAD ', b'OPTIONS ', b'PATCH ')


def read_pcap(f):
    b = open(f, 'rb').read(); rows, i, t0, tls = [], 24, None, {}
    while i + 16 <= len(b):
        sec, us, n, full = struct.unpack('<IIII', b[i:i + 16]); p = b[i + 16:i + 16 + n]; i += 16 + n
        if p[12:14] != b'\x08\x00': continue
        t = sec * 1000 + us / 1000; t0 = t if t0 is None else t0; ip = p[14:]; hl = (ip[0] & 15) * 4; size = struct.unpack('>H', ip[2:4])[0]; ip = ip[:size]
        src, dst = '.'.join(map(str, ip[12:16])), '.'.join(map(str, ip[16:20])); body = ip[hl:]
        r = dict(t=round(t - t0, 2), src=src, dst=dst, frm=WHO.get(src, src), to=WHO.get(dst, dst), bytes=size, data=0, hops=ip[8], proto='IP', what='')
        if ip[9] == 6:
            sp, dp, seq, ack = struct.unpack('>HHII', body[:12]); off = (body[12] >> 4) * 4; fl = body[13]; d = body[off:]
            names = [k for k, m in (('SYN', 2), ('FIN', 1), ('RST', 4), ('ACK', 16)) if fl & m]
            r.update(proto='TCP', sport=sp, dport=dp, seq=seq, ack=ack, flags=names, data=len(d), window=struct.unpack('>H', body[14:16])[0], payload=d, header=hl + off, scale=wscale(body[20:off])); label(r, d, tls)
        elif ip[9] == 17:
            sp, dp = struct.unpack('>HH', body[:4]); d = body[8:]; r.update(proto='UDP', sport=sp, dport=dp, data=len(d), payload=d)
            if 53 in (sp, dp): r['proto'] = 'DNS'; r['what'] = dns_text(d)
            elif 443 in (sp, dp): r['proto'] = 'QUIC'; r['what'] = quic_text(d)
        elif ip[9] == 1:
            ty, co = body[0], body[1]; r['proto'] = 'ICMP'; r['data'] = max(0, len(body) - 8)
            r['what'] = {(8, 0): 'echo request', (0, 0): 'echo reply', (11, 0): 'hop limit used up', (3, 4): 'too big, the limit is %d' % struct.unpack('>H', body[6:8])[0], (3, 3): 'port not in use', (3, 1): 'computer not reachable'}.get((ty, co), f'type {ty} code {co}')
        rows.append(r)
    scale = {}
    for r in rows:                                                # room: the window in bytes; the SYN says by how much the 16-bit field is multiplied
        if 'seq' in r:
            k = (r['src'], r['sport'], r['dst'], r['dport'])
            if 'SYN' in r['flags']: scale[k] = r.pop('scale')
            else: r.pop('scale')
            r['room'] = r['window'] << (0 if 'SYN' in r['flags'] else scale.get(k, 0))
    first = {}
    for r in rows:                                                # sequence numbers counted from 0 for each direction
        if 'seq' in r:
            k = (r['src'], r['sport'], r['dst'], r['dport'])
            if 'SYN' in r['flags'] or k not in first: first[k] = r['seq'] - (0 if 'SYN' in r['flags'] else 1)
    for r in rows:
        if 'seq' in r:
            k = (r['src'], r['sport'], r['dst'], r['dport']); r['seq'] = (r['seq'] - first[k]) % 2 ** 32
            if k[2:] + k[:2] in first and 'ACK' in r['flags']: r['ack'] = (r['ack'] - first[k[2:] + k[:2]]) % 2 ** 32
    seen = {}
    for r in rows:                                                # a segment sent a second time
        if r.get('data') and 'seq' in r:
            k = (r['src'], r['sport'], r['dport'], r['seq'])
            if k in seen: r['what'] = 'SENT AGAIN ' + r['what']; r['again'] = True
            seen[k] = 1
    return rows


def wscale(o):
    while o and o[0]:
        if o[0] == 3: return o[2]
        o = o[1:] if o[0] == 1 else o[o[1]:]
    return 0


def label(r, d, tls):
    k = (r['src'], r['sport'], r['dst'], r['dport'])
    if not d: r['what'] = '+'.join(r['flags']); return
    if d[:4] == b'SSH-': r['proto'] = 'SSH'; r['what'] = d.split(b'\r\n')[0].decode(errors='replace'); return
    if d.startswith(METHODS) or d[:5] == b'HTTP/': r['proto'] = 'HTTP'; r['what'] = d.split(b'\r\n')[0].decode(errors='replace')[:70]; return
    if k not in tls and d[0] in (22,) and d[1:2] == b'\x03': tls[k] = [r['seq'], 0]          # next sequence number, bytes left of the open record
    if k in tls:
        r['proto'] = 'TLS'; nxt, left = tls[k]; what = []
        if r['seq'] != nxt: r['what'] = 'encrypted'; return
        j = left
        while j + 5 <= len(d):
            ty, ln = d[j], struct.unpack('>H', d[j + 3:j + 5])[0]; what.append(HAND.get(d[j + 5], 'handshake') if ty == 22 and j + 5 < len(d) and d[j + 5] in HAND else RECORD.get(ty, '?')); j += 5 + ln
        tls[k] = [(nxt + len(d)) % 2 ** 32, max(0, j - len(d))]; one = []
        for w in what: one.append(w) if not one or one[-1].split(' x')[0] != w else one.__setitem__(-1, w + ' x' + str(int((one[-1].split(' x') + ['1'])[1]) + 1))
        r['what'] = ', '.join(one) if what else 'more of the same record'; return
    r['what'] = 'data'


def dns_text(d):
    try:
        import dns.message, dns.rcode
        m = dns.message.from_wire(d); q = m.question[0]; from dns.rdatatype import to_text
        if not m.flags & 0x8000: return f'question: {q.name} {to_text(q.rdtype)}'
        A = [f'{x} ({s.ttl} s)' for s in m.answer for x in s]; N = [f'ask {x}' for s in m.authority for x in s if s.rdtype == 2]
        return 'answer: ' + (', '.join(A) or ', '.join(N) or ('no such name' if m.rcode() == 3 else dns.rcode.to_text(m.rcode()) if m.rcode() else f'no {to_text(q.rdtype)}'))
    except Exception as e: return 'DNS?'


def quic_text(d):
    out, i = [], 0
    def vi(i): n = 1 << (d[i] >> 6); return int.from_bytes(d[i:i + n], 'big') & ((1 << (8 * n - 2)) - 1), i + n
    while i < len(d):
        if not d[i] & 0x80: out.append('1-RTT') if d[i] & 0x40 else None; break
        ty = ['Initial', '0-RTT', 'Handshake', 'Retry'][(d[i] >> 4) & 3]; out.append(ty); j = i + 5
        if ty == 'Retry': break
        j += 1 + d[j]; j += 1 + d[j]
        if ty == 'Initial': n, j = vi(j); j += n
        n, j = vi(j); i = j + n
    return ' + '.join(dict.fromkeys(out)) + (' (padded)' if len(d) >= 1200 and out[:1] == ['Initial'] else '')


def print_rows(rows, seq=False, limit=None, only=None):
    print(f'{"ms":>8}  {"from":<16} {"to":<16} {"kind":<5} {"bytes":>6}  what')
    L = [r for r in rows if not only or only(r)]
    for i, r in enumerate(L):
        if limit and limit <= i < len(L) - 3:
            if i == limit: print(f'{"...":>8}  {len(L) - limit - 3} more')
            continue
        s = f'  [{r["seq"]}..{r["seq"] + r["data"]}) ack {r["ack"]}' if seq and 'seq' in r else ''
        print(f'{r["t"]:8.1f}  {r["frm"]:<16} {r["to"]:<16} {r["proto"]:<5} {r["bytes"]:>6}  {r["what"]}{s}')


def trips(rows, me='laptop', trip=TRIP):
    """Trips one after the other, as this computer sees them: it sends, and the first packet that can be an answer (a trip later) ends the trip.
    A bare ACK starts a trip only if more comes right after one trip (a sender that waited for it); otherwise the other side was simply working."""
    n, start, bare = 0, None, False
    for r in rows:
        if r['frm'] == me:
            empty = r['proto'] == 'TCP' and r.get('flags') == ['ACK'] and not r['data']
            if start is None or (bare and not empty): start, bare = r['t'], empty
        elif r['to'] == me and start is not None and r['t'] - start >= .95 * trip:
            if not bare or r['t'] - start <= 1.4 * trip: n += 1
            start = None
    return n


def count(rows, me='laptop', trip=TRIP):
    up, down = [r for r in rows if r['frm'] == me], [r for r in rows if r['to'] == me]
    return dict(packets=len(rows), up=len(up), down=len(down), bytes=sum(r['bytes'] for r in rows), bytes_up=sum(r['bytes'] for r in up), bytes_down=sum(r['bytes'] for r in down), trips=trips(rows, me, trip), ms=rows[-1]['t'] if rows else 0)


def head(lesson, title): print(f'== lesson {lesson}: {title} ==')
