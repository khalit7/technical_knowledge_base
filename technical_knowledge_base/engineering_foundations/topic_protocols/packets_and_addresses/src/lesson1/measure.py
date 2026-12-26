"""Every run of lesson 1. In the world's container (see run.sh beside this file):  python measure.py [names]  prints what the page shows and writes /out/<name>.json"""
import random, statistics, sys
from homes import *

RUNS = {}
def run(f): RUNS[f.__name__] = f; return f
def pings(cap): return [r for r in cap.stop() if r['proto'] == 'ICMP']


@run
def puzzle():
    """both laptops ping the server; what the laptops send, what the server sees, what comes back"""
    out = {}
    with Homes() as w:
        for c in ('laptop', 'ben'): out['address ' + c] = str(w.show(c, 'ip -br address show eth0'))
        caps = {c: w.capture(c, filt='icmp') for c in ('laptop', 'ben', 'front')}
        a, b = w.spawn('laptop', 'ping -c 1 203.0.113.10'), w.spawn('ben', 'sleep .01; ping -c 1 203.0.113.10'); out['ping laptop'], out['ping ben'] = a.communicate()[0], b.communicate()[0]
        for c, cap in caps.items():
            out[c] = [row(r) for r in pings(cap)]; print('seen by', c); [print('  ', r) for r in out[c]]
        t = w.spawn('front', ['tcpdump', '-n', '-l', '-c', '2', 'icmp[icmptype] == icmp-echo']); time.sleep(.6)
        a, b = w.spawn('laptop', 'ping -c 1 203.0.113.10'), w.spawn('ben', 'sleep .05; ping -c 1 203.0.113.10'); a.wait(); b.wait(); out['tcpdump'] = t.communicate()[0]; print(out['tcpdump'])
    return out


@run
def label():
    """one packet of a ping, all its bytes; and a question of 4,000 letters, cut into packets"""
    out = {}
    with Homes('app') as w:
        cap = w.capture('laptop', filt='icmp'); w.run('laptop', 'ping -c 1 203.0.113.10'); time.sleep(.2); cap.p.send_signal(signal.SIGINT); cap.p.wait()
        raw = open(cap.f, 'rb').read()[24 + 16 + 14:][:84]; out['bytes'] = raw.hex(' '); print(raw[:20].hex(' ')); print(raw[20:].hex(' '))
        s = 0
        for i in range(0, 20, 2): s += int.from_bytes(raw[i:i + 2], 'big')
        while s >> 16: s = (s & 0xffff) + (s >> 16)
        out['checksum over the 20 bytes, ffff when right'] = hex(s)
        for n in (23, 4000):
            text = ('What colour is the sky? ' * 200)[:n]; cap = w.capture('laptop', filt='tcp port 80')
            w.run('laptop', ['curl', '-s', 'http://chat.test/v1/messages', '--json', json.dumps({'messages': [{'role': 'user', 'content': text}]})])
            rows = [r for r in cap.stop() if r['src'] == '192.168.1.20' and r['data']]; out[f'question of {n}'] = [dict(t=r['t'], src=r['src'], dst=r['dst'], bytes=r['bytes'], data=r['data'], first=r['payload'][:30].decode(errors='replace')) for r in rows]; print(n, out[f'question of {n}'])
        out['mtu'] = str(w.run('laptop', 'ip link show eth0')); print(out['mtu'])
    return out


@run
def next_step():
    """the tables, and what each computer decides"""
    out = {}
    with Homes() as w:
        for c in ('laptop', 'router', 'middle', 'front'): out['table ' + c] = str(w.show(c, 'ip route'))
        for c, a in (('laptop', '192.168.1.21'), ('laptop', '203.0.113.10'), ('router', '203.0.113.10'), ('router', '192.168.1.20'), ('middle', '203.0.113.10'), ('middle', '198.51.100.7'), ('middle', '192.168.1.20')): out[f'{c} to {a}'] = str(w.show(c, 'ip route get ' + a))
        # the local delivery, with the world's shortcut (hardware addresses known from the start) taken away
        w._in('laptop', 'ip neigh flush all nud permanent; ip neigh flush all'); w._in('phone', 'ip neigh flush all nud permanent; ip neigh flush all')
        t = w.spawn('laptop', ['tcpdump', '-n', '-e', '-l', '-c', '4', 'arp or icmp']); time.sleep(.6); w.run('laptop', 'ping -c 1 192.168.1.21'); out['arp'] = t.communicate()[0]; print(out['arp']); out['neigh'] = str(w.show('laptop', 'ip neigh'))
    return out


@run
def seeing():
    """five pings; traceroute; packet by packet; with a router that keeps silent; with a server that keeps silent"""
    out = {}
    with Homes() as w:
        out['ping'] = str(w.show('laptop', 'ping -c 5 203.0.113.10')); out['ping router'] = str(w.show('laptop', 'ping -c 5 192.168.1.1'))
        out['trace'] = str(w.show('laptop', 'traceroute -n -q 1 203.0.113.10')); time.sleep(1.5)
        cap = w.capture('laptop'); out['trace slow'] = str(w.run('laptop', 'traceroute -n -q 1 -N 1 203.0.113.10')); out['packets'] = [row(r) for r in cap.stop()]; [print('  ', r) for r in out['packets']]
        time.sleep(1.5); out['trace three'] = str(w.show('laptop', 'traceroute -n 203.0.113.10')); time.sleep(1.5)
        out['trace -I'] = str(w.show('laptop', 'traceroute -n -q 1 -I 203.0.113.10')); time.sleep(1.5)
        out['version'] = str(w.run('laptop', 'ping -V; traceroute --version 2>&1 | head -2')); print(out['version'])
        w._in('middle', 'nft add table ip hush; nft "add chain ip hush o { type filter hook output priority 0; }"; nft add rule ip hush o icmp type time-exceeded counter drop')
        out['silent router'] = str(w.show('laptop', 'traceroute -n -q 1 203.0.113.10')); out['ping, silent router'] = str(w.show('laptop', 'ping -c 3 203.0.113.10'))
        w._in('middle', 'nft delete table ip hush'); time.sleep(1.5)
        w._in('front', 'nft add table ip hush; nft "add chain ip hush i { type filter hook input priority 0; }"; nft add rule ip hush i udp dport 33434-33534 counter drop')
        out['silent server'] = str(w.show('laptop', 'traceroute -n -q 1 -m 6 203.0.113.10')); out['silent server, -I'] = str(w.show('laptop', 'traceroute -n -q 1 -I -m 6 203.0.113.10'))
    return out


@run
def circle():
    """a wrong line in the middle router: it sends the server's packets to Ben's router, whose way out is the middle router"""
    out = {}
    with Homes() as w:
        quiet = 'nft add table ip q; nft "add chain ip q o { type filter hook output priority 0; }"; nft add rule ip q o icmp type redirect drop'      # no hints about a shorter way
        w._in('benrouter', 'nft delete table ip home; ' + quiet); w._in('middle', quiet + '; ip route replace 203.0.113.0/24 via 198.51.100.8')
        for _ in range(8):                                        # the first ping gets no report: Linux waits about a second between two reports to one receiver, and each redirect (even one that is dropped here) restarts this wait (IcmpOutRateLimitHost 1, IcmpOutTimeExcds 0). With translation left on in Ben's router the packet crosses 4 times and nobody reports
            if 'exceeded' in str(w.run('laptop', 'ping -c 1 -t 5 -W 2 203.0.113.10')): break
        cap, home = w.capture('benrouter', dev='line', filt='icmp'), w.capture('laptop', filt='icmp'); out['ping'] = str(w.show('laptop', 'ping -c 1 -W 6 203.0.113.10')); out['at the laptop'] = [row(r) for r in home.stop()]; print(out['at the laptop']); rows = [r for r in cap.stop() if r['what'] == 'echo request']
        out['seen on the line'] = [(round(r['t'], 1), r['hops']) for r in rows]; print(len(rows), out['seen on the line'])
        time.sleep(4); out['trace'] = str(w.show('laptop', 'traceroute -n -q 1 -m 8 203.0.113.10'))
    return out


@run
def no_promise():
    """ten small packets, 20 ms apart, over a line that was told to lose, double and delay some"""
    out = {}
    with Homes() as w:
        for seed in range(1, 300):
            w._in('middle', f'tc qdisc replace dev line root netem delay 40ms 25ms loss random 15% duplicate 15% seed {seed}')
            cap, far = w.capture('laptop', filt='icmp'), w.capture('front', filt='icmp'); o = str(w.run('laptop', 'ping -c 10 -i .02 -W 1 203.0.113.10')); rows, there = cap.stop(), far.stop()
            seq = [int(m) for m in re.findall(r'icmp_seq=(\d+)', o)]; lost = 10 - len(set(seq)); dup = len(seq) - len(set(seq)); first = [x for i, x in enumerate(seq) if x not in seq[:i]]; late = first != sorted(first)
            if lost == 1 and dup == 1 and late and not {4, 5, 6, 7} <= set(seq):      # one of each, and the lost one in the middle, so that the figure shows all three
                out.update(seed=seed, ping=o, order=seq, at_the_server=[(r['t'], r['what']) for r in there], capture=[row(r) for r in rows]); print(seed, o, seq); [print('  ', r) for r in out['capture']]; break
        w.delay(40)
    return out


@run
def translation():
    """laptop and phone ask the same server with the same number; the router's table; and a packet from outside that nobody asked for"""
    out = {}
    with Homes() as w:
        caps = {c: w.capture(c, filt='icmp') for c in ('laptop', 'phone', 'front')}
        a, b = w.spawn('laptop', 'ping -c 1 -e 7 203.0.113.10'), w.spawn('phone', 'sleep .01; ping -c 1 -e 7 203.0.113.10'); out['ping'] = [a.communicate()[0], b.communicate()[0]]
        out['table'] = w.run('router', 'conntrack -L -p icmp').out; print(out['ping'], out['table'])
        import struct as S
        for c, cap in caps.items():
            time.sleep(.1); cap.p.send_signal(signal.SIGINT); cap.p.wait(); b_ = open(cap.f, 'rb').read(); i = 24; L = []
            while i + 16 <= len(b_):
                n = S.unpack('<I', b_[i + 8:i + 12])[0]; p = b_[i + 30:i + 16 + n]; i += 16 + n; L.append(dict(src='.'.join(map(str, p[12:16])), dst='.'.join(map(str, p[16:20])), kind='ask' if p[20] == 8 else 'answer', number=S.unpack('>H', p[24:26])[0]))
            out[c] = L; print(c, L)
        out['uninvited, to the router'] = str(w.show('front', 'ping -c 2 -W 1 198.51.100.7')); out['uninvited, to the laptop'] = str(w.show('front', 'ping -c 2 -W 1 192.168.1.20'))
        out['middle to the laptop'] = str(w.show('middle', 'ip route get 192.168.1.20'))
    return out


@run
def routine():
    """the three commands on a whole way and on four broken ones"""
    out = {}
    def three(w, name):
        out[name] = [str(w.show('laptop', c)) for c in ('ip route', 'ping -c 3 192.168.1.1', 'traceroute -n -q 1 -m 5 203.0.113.10')]; time.sleep(1.5)
    with Homes() as w:
        w._in('laptop', 'ip neigh flush all nud permanent')
        print('--- whole'); three(w, 'whole')
        print('--- no way out in the laptop'); w._in('laptop', 'ip route del default'); three(w, 'computer'); out['computer ping'] = str(w.show('laptop', 'ping -c 1 203.0.113.10')); w._in('laptop', 'ip route add default via 192.168.1.1')
        print('--- the middle router loses everything'); w.cut(); three(w, 'further'); w.mend()
        print('--- cut behind the home router'); w._in('router', 'ip link set line down'); three(w, 'line down'); w._in('router', 'ip link set line up; ip route add default via 198.51.100.1')
        print('--- the router is off'); w._in('router', 'ip link set home down'); w._in('laptop', 'ip neigh flush all'); three(w, 'router')
    return out


@run
def lines():
    """the live box: which line wins, asked from the kernel. Three presets with all their example addresses, and 200 random tables"""
    P = json.load(open(HERE_ + '/presets.json')); cases = []
    pid = subprocess.Popen(['unshare', '-n', 'sleep', '60']); time.sleep(.3); ns = lambda c: subprocess.run(['nsenter', '-t', str(pid.pid), '-n', 'sh', '-c', c], capture_output=True, text=True)
    ns(''.join(f'ip link add d{i} type dummy; ip link set d{i} up;' for i in range(8)))
    def ask(table, address, kind):
        ns('ip route flush table main')
        for i, r in enumerate(table):
            o = ns(f'ip route add {r} dev d{i}'); assert not o.returncode, (r, o.stderr)
        o = ns(f'ip route get {address}'); m = re.search(r' dev d(\d)', o.stdout); cases.append(dict(kind=kind, table=table, address=address, win=int(m[1]) if m else None, says=(o.stdout or o.stderr).split('\n')[0].strip()))
    for p in P:
        for a in p['try']: ask([l[0] for l in p['lines']], a, p['name'])
    R = random.Random(1)
    for _ in range(200):
        base = [R.choice([x for x in range(1, 224) if x != 127]), R.randrange(256), R.randrange(256), R.randrange(256)]; num = lambda b: b[0] << 24 | b[1] << 16 | b[2] << 8 | b[3]; dot = lambda n: '.'.join(str(n >> s & 255) for s in (24, 16, 8, 0)); n = num(base); T = set()
        while len(T) < R.randint(2, 7):
            k = R.choice([0] + list(range(4, 33))); v = n ^ (R.getrandbits(32) >> R.choice([8, 12, 16, 20, 24, 28, 32])); v = v & (0xffffffff << (32 - k)) & 0xffffffff
            if v >> 24 in range(1, 224) and v >> 24 != 127 or k == 0: T.add('default' if k == 0 else f'{dot(v)}/{k}')
        T = sorted(T); R.shuffle(T); ask(T, dot(n), 'random')
    pid.kill(); w = [c['win'] for c in cases]; print(len(cases), 'cases,', w.count(None), 'without a matching line;', sum(c['kind'] == 'random' for c in cases), 'random'); print(cases[0], cases[-1]); return cases


if __name__ == '__main__':
    HERE_ = os.path.dirname(os.path.realpath(__file__))
    for n in sys.argv[1:] or RUNS:
        print(f'\n===== {n}: {RUNS[n].__doc__}'); r = RUNS[n](); json.dump(r, open(f'/out/{n}.json', 'w'), indent=1)
