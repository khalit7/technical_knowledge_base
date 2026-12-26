"""Every run of lesson 4. In the world's container (see run.sh beside this file):  python measure.py [names]  prints what the page shows and writes /out/<name>.json"""
import collections, sys
from names import *

RUNS = {}
def run(f): RUNS[f.__name__] = f; return f
def until(t0, t):
    while time.monotonic() - t0 < t: time.sleep(.01)
CURL = """curl -sS https://chat.test/v1/messages --json '{"question":"What colour is the sky?"}'"""


@run
def puzzle():
    """Ana asks at 0 and 20 s; chat.test moves at 25 s; both try the service at 45 s; Ana asks again at 65 s"""
    out = {'asks': []}
    with Names('front', 'app') as w:
        w.forget_names(); t0 = time.monotonic()
        def ana(t): until(t0, t); d = w.dig(); d['at'] = t; out['asks'].append(d); print('Ana asks', d)
        ana(0); out['before'] = str(w.show('laptop', CURL)); ana(20); until(t0, 25); w.dns('chat.test', NEW, 60); w.refuse(OLD); print('moved')
        until(t0, 45); out['ana'] = str(w.show('laptop', CURL)); out['ben'] = str(w.bens(CURL)); print("ben$", out['ben']); ana(45)
        out['short'] = {k: v.out.strip() for k, v in dict(ana=w.run('laptop', 'dig +short chat.test'), ben=w.bens('dig +short chat.test'), source=w.run('laptop', 'dig +short @192.0.2.30 chat.test')).items()}; print(out['short'])
        out['answer line'] = str(w.show('laptop', 'dig +noall +answer chat.test'))
        ana(65); out['after'] = str(w.show('laptop', CURL))
    return out


@run
def walk():
    """one look-up when nobody has the answer, and one when the resolver has it: the whole output, the packets, five repeats"""
    out = {'cold': [], 'warm': [], 'cold questions': [], 'warm questions': []}
    with Names() as w:
        for i in range(5):
            w.forget_names(); a, b = w.capture('laptop', filt='udp port 53'), w.capture('resolver', filt='udp port 53'); o = w.run('laptop', 'dig chat.test'); ra, rb = a.stop(), b.stop()
            out['cold'].append(int(re.search(r'Query time: (\d+)', o.out)[1])); out['cold questions'].append(len(questions(rb)))
            if not i: out['dig'] = o.out; out['laptop'] = [row(r) for r in ra]; out['resolver'] = [row(r) for r in rb]; print(o.out); print_rows(ra); print_rows(rb)
            b = w.capture('resolver', filt='udp port 53'); o = w.run('laptop', 'dig chat.test'); rb = b.stop(); out['warm'].append(int(re.search(r'Query time: (\d+)', o.out)[1])); out['warm questions'].append(len(questions(rb)))
        out['steps'] = [str(w.show('resolver', f'dig +norecurse @{a} chat.test | grep -vE "^;|^$"')) for a in ('192.0.2.10', '192.0.2.20', '192.0.2.30')]
        out['other name'] = []
        for n in ('login.test', 'tools.test', 'jump.test', 'calendar.test', 'customer.test'): b = w.capture('resolver', filt='udp port 53'); d = w.dig(n); out['other name'].append([n, d['ms'], [[row(r)['to'], row(r)['what']] for r in questions(b.stop())]])
    print({k: v for k, v in out.items() if k not in ('dig', 'laptop', 'resolver')}); return out


@run
def no():
    """a typing mistake, twice; and a name that is asked for before it exists"""
    out = {}
    with Names() as w:
        w.forget_names(); w.dig(); out['typo'] = []                        # five mistyped names, each looked up twice
        for name in ('chatt.test', 'chta.test', 'caht.test', 'hcat.test', 'cha.test'):
            for _ in range(2): b = w.capture('resolver', filt='udp port 53'); d = w.dig(name); d['questions'] = len(questions(b.stop())); d['name'] = name; out['typo'].append(d); print(d)
        out['typo dig'] = str(w.show('laptop', 'dig chatt.test')); out['curl'] = str(w.show('laptop', 'curl -sS https://chatt.test/')); out['python'] = str(w.show('laptop', [PY, '-c', 'import socket; socket.getaddrinfo("chatt.test", 443)'])).split('\n')[-1]; print(out['python'])
        w.forget_names(); w.dig(); t0 = time.monotonic(); out['early'] = []                       # forgotten again: Unbound gives a new no the seconds that are left of the last one under test
        for t in (0, 10, 20, 31):
            until(t0, t)
            d = w.dig('voice.test'); d['at'] = t; d['source'] = w.dig('voice.test', '192.0.2.20')['status'] if t < 5 else w.dig('voice.test', SOURCE)['address']; out['early'].append(d); print(d)
            if t == 0: until(t0, 5); w.dns('voice.test', '203.0.113.88', 60); print('created')
    return out


@run
def ipv6():
    """why Ana's error took 181 ms: five times, curl to the closed old place 35 s after the resolver learned that there is no IPv6 address, and once more right after it"""
    out = {'later': [], 'at once': []}; ms = lambda o: int(re.search(r'after (\d+) ms', str(o))[1])
    with Names('front', 'app') as w:
        w.refuse(OLD)
        for _ in range(5):
            w.forget_names(); t0 = time.monotonic(); w.run('laptop', CURL); until(t0, 35)
            for k in ('later', 'at once'): b = w.capture('resolver', filt='udp port 53'); o = w.run('laptop', CURL); out[k].append([ms(o), [row(r)['what'] for r in questions(b.stop())]])
        out['no'] = str(w.show('laptop', 'dig @192.0.2.30 chat.test AAAA | grep -E "status|SOA"'))
    print(out); return out


@run
def moves():
    """the same move three times, at once and with names of their own: nothing lowered; lowered, but only one second before; lowered one whole time to live before"""
    N = {'plain.test': (None, 42), 'hurry.test': (41, 42), 'careful.test': (2, 42)}; out = {n: dict(lowered=a, moved=b, old=30, low=5, answers=[]) for n, (a, b) in N.items()}
    with Names() as w:
        for n in N: w.dns(n, OLD, 30)
        w.forget_names(); [w.dig(n) for n in N]; w.forget_names(); t0 = time.monotonic(); done = set()
        for t in range(0, 76):
            until(t0, t)
            for n, (low, move) in N.items():
                if low == t: w.dns(n, OLD, 5)
                if move == t: w.dns(n, NEW, 5 if low else 30)
            until(t0, t + .1); ps = {n: w.spawn('laptop', ['dig', '+noall', '+answer', n]) for n in N}
            for n, p in ps.items(): f = p.communicate()[0].split(); out[n]['answers'].append([t, f[4], int(f[1])])
        for n, o in out.items():
            old = [t for t, a, _ in o['answers'] if a == OLD and t >= o['moved']]; o['last old'] = max(old) if old else None; o['first new'] = min(t for t, a, _ in o['answers'] if a == NEW); print(n, o['lowered'], o['moved'], 'last old', o['last old'], 'first new', o['first new'], [(t, a[-2:], l) for t, a, l in o['answers']])
    return out


@run
def kinds():
    """other kinds of entries, and one name with several addresses"""
    out = {}
    with Names() as w:
        w.stop('dns_authority'); s = w.spawn('authority', [PY, f'{MINE}/sources.py'], log=f'{RUN}/log/sources.log'); w.procs['sources'] = s; w.wait('authority', None, 53, s, 'sources'); w.forget_names()
        for k, c in dict(A='chat.test', CNAME='www.chat.test', MX='chat.test MX', TXT='chat.test TXT', NS='chat.test NS', several='models.chat.test').items(): out[k] = str(w.show('laptop', 'dig +noall +answer ' + c))
        out['order'] = [w.run('laptop', 'dig +short models.chat.test').out.split() for _ in range(60)]; print(collections.Counter(o[0] for o in out['order']))
        out['python several'] = str(w.show('laptop', [PY, '-c', 'import socket\nfor a in socket.getaddrinfo("models.chat.test", 443, type=socket.SOCK_STREAM): print(a[4])']))
        out['no kind'] = str(w.show('laptop', 'dig models.chat.test MX | grep -E "status|SOA"'))
    return out


@run
def computer():
    """who is asked on the laptop: the hosts file, the list of resolvers, and a list whose first resolver is silent or broken"""
    out = {}
    hosts = open('/etc/hosts').read(); PYASK = [PY, '-c', 'import socket; print(socket.getaddrinfo("chat.test", 443)[0][4][0])']
    def ask(w, c=PYASK): o = w.run('laptop', c); return dict(says=str(o).split('\n')[-1], ms=round(o.ms))
    with Names() as w:
        out['resolv.conf'] = str(w.show('laptop', 'cat /etc/resolv.conf')); out['nsswitch'] = str(w.show('laptop', 'grep hosts: /etc/nsswitch.conf')); w.dig()
        cap = w.capture('laptop', filt='udp port 53'); out['python'] = str(w.show('laptop', PYASK)); out['python packets'] = [row(r) for r in cap.stop()]; print_rows([]); print(out['python packets'])
        open('/etc/hosts', 'a').write('203.0.113.99 chat.test\n'); out['hosts'] = {}
        for k, c in (('getent', 'getent ahostsv4 chat.test'), ('python', PYASK), ('dig', 'dig +short chat.test')):
            cap = w.capture('laptop', filt='udp port 53'); out['hosts'][k] = str(w.show('laptop', c)); q = questions(cap.stop(), 'laptop'); out['hosts'][k + ' questions'] = [r['what'] for r in q]
        print(out['hosts']); open('/etc/hosts', 'w').write(hosts)
        prog = 'import socket, time\nt = time.perf_counter()\ntry: a = socket.getaddrinfo("chat.test", 443)[0][4][0]\nexcept OSError as e: a = e\nprint(round((time.perf_counter() - t) * 1000), a)'
        for name, L, n in (('one, fine', ['192.0.2.53'], 5), ('first reports an error', ['192.0.2.55', '192.0.2.53'], 5), ('first is silent', ['192.0.2.99', '192.0.2.53'], 5), ('only one, silent', ['192.0.2.99'], 3), ('only one, error', ['192.0.2.55'], 3)):
            w.asks(*L); w.dig(at='192.0.2.53'); R = [w.run('laptop', [PY, '-c', prog]).out.strip().split(' ', 1) for _ in range(n)]; out[name] = dict(ms=[int(r[0]) for r in R], says=R[0][1]); print(name, out[name])
        w.asks('192.0.2.99'); out['dig, silent'] = str(w.show('laptop', 'dig chat.test')); out['curl, silent'] = str(w.show('laptop', 'curl -sS https://chat.test/')); w.asks('192.0.2.55'); out['dig, error'] = str(w.show('laptop', 'dig chat.test')); out['curl, error'] = str(w.show('laptop', 'curl -sS https://chat.test/')); w.asks('192.0.2.53')
        w.asks('192.0.2.99', '192.0.2.53'); cap = w.capture('laptop', filt='udp port 53'); ask(w); out['silent packets'] = [row(r) for r in cap.stop()]; print(*out['silent packets'], sep='\n')
        w.asks('192.0.2.99'); cap = w.capture('laptop', filt='udp port 53'); ask(w); out['one silent packets'] = [row(r) for r in cap.stop()]; print(*out['one silent packets'], sep='\n')
    return out


CLIENT = r'''
import httpx, json, sys, time
url = "https://chat.test/health"; client = httpx.Client() if sys.argv[1] == "kept" else httpx; t0 = time.monotonic()
for i in range(8):
    while time.monotonic() - t0 < 2 * i: time.sleep(.01)
    with client.stream("GET", url) as r: print(json.dumps([2 * i, r.extensions["network_stream"].get_extra_info("server_addr")[0], r.status_code]), flush=True); list(r.iter_bytes())
'''
@run
def kept():
    """a request every 2 seconds, with one client kept and with a new connection each time, while the name moves at 5 s (time to live 5 s; the old place goes on working)"""
    with Names('front', 'app') as w:
        out = {'httpx': w.run('laptop', f'{PY} -c "import httpx; print(httpx.__version__)"').out.strip()}
        for mode in ('kept', 'new'):
            w.dns('chat.test', OLD, 5); w.forget_names(); cap = w.capture('laptop', filt='udp port 53')
            p = subprocess.Popen(w.cmd('laptop', [PY, '-c', CLIENT, mode]), stdout=subprocess.PIPE, text=True, env=w.env()); L = [json.loads(p.stdout.readline())]
            t0 = time.monotonic(); time.sleep(5); w.dns('chat.test', NEW, 5); L += [json.loads(l) for l in p.stdout]; p.wait(); rows = cap.stop()
            q = questions(rows, 'laptop'); out[mode] = dict(places=L, questions=len(q), pairs=sum(r['what'].endswith(' A') for r in q)); print(mode, out[mode])
    return out


@run
def routine():
    """three answers to one question, on a whole network and on five broken ones"""
    out = {}; hosts = open('/etc/hosts').read()
    def three(w, case, name='chat.test'):
        o = [w.run('laptop', c).out.strip() for c in (f'dig +short @{SOURCE} {name}', f'dig +short {name}', f'getent ahostsv4 {name}')]; out[case] = o; print(case, o)
    with Names() as w:
        w.dig(); out['NS'] = str(w.show('laptop', 'dig +short NS chat.test')); out['at ns1'] = str(w.show('laptop', 'dig +short @ns1.chat.test chat.test')); three(w, 'before the move')
        w.dns('chat.test', NEW, 60); three(w, 'resolver still old'); w.forget_names(); three(w, 'all new')
        open('/etc/hosts', 'a').write(f'{OLD} chat.test\n'); three(w, 'hosts file'); open('/etc/hosts', 'w').write(hosts)
        w.dns('chat.test', OLD, 60); w.forget_names(); three(w, 'forgotten at the source'); w.dig('early.test'); w.dns('early.test', '203.0.113.88', 60); three(w, 'asked too early', 'early.test')
        w.dns('chat.test', NEW, 60); w.forget_names(); out['whole'] = {c: str(w.show('laptop', c)) for c in ('dig +noall +answer chat.test', 'dig +noall +answer @192.0.2.30 chat.test', 'getent ahostsv4 chat.test')}
    return out


SETTINGS = json.load(open(MINE + '/settings.json'))
@run
def live():
    """the live box: its three settings, each with a name of its own, all at once"""
    out = [dict(s, answers=[]) for s in SETTINGS]
    with Names() as w:
        for i, s in enumerate(SETTINGS): w.dns(f'live{i}.test', OLD, s['ttl'])
        w.dig('live0.test'); [w.dig(f'live{i}.test') for i in range(3)]; w.forget_names(); w.dig('login.test')          # the servers of test are known, the three names are not
        t0 = time.monotonic(); ev = sorted([(t, 1, i) for i, s in enumerate(SETTINGS) for t in s['asks']] + [(s['move'], 0, i) for i, s in enumerate(SETTINGS)])
        for t, ask, i in ev:
            until(t0, t + (.1 * i if ask else 0))
            if ask: d = w.dig(f'live{i}.test'); out[i]['answers'].append([t, 'new' if d['address'] == NEW else 'old', d['left']]); print(i, out[i]['answers'][-1])
            else: w.dns(f'live{i}.test', NEW, SETTINGS[i]['ttl'])
    return out


if __name__ == '__main__':
    for n in sys.argv[1:] or RUNS:
        print(f'\n===== {n}: {RUNS[n].__doc__}'); r = RUNS[n](); json.dump(r, open(f'/out/{n}.json', 'w'), indent=1)
