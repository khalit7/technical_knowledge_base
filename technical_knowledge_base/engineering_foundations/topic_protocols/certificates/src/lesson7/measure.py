"""Every run of lesson 7, inside the course's sealed container (run.sh). Each function writes out/<name>.json. Nothing leaves the container; every key is made there and thrown away with it."""
import datetime as dt, json, os, re, sys
sys.path[:0] = ['/mine']
import pki
from netw import *
from by_hand import BODY
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID as EKU
KEYS, _sign = {}, pki.sign


def sign(subject, key, issuer, issuer_key, *a, **k): KEYS[issuer] = issuer_key; KEYS.setdefault(subject, key); return _sign(subject, key, issuer, issuer_key, *a, **k)
pki.sign = sign                                                # the world throws its authorities' keys away; this lesson needs them for further certificates
P, F = f'{RUN}/pki', '/tmp/l7'; os.makedirs(F, exist_ok=True)
def save(name, d): json.dump(d, open(f'/out/{name}.json', 'w'), indent=1); print(f'-- {name}'); print(json.dumps(d, indent=1)[:9000])
def world(*parts, **k): w = World(*(parts or ('front', 'app')), **k); w.run('laptop', 'dig chat.test'); return w
def first(o): return next((l for l in (o.err + '\n' + o.out).split('\n') if l.strip()), '')
new = lambda: ec.generate_private_key(ec.SECP256R1())
now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0); DAY = dt.timedelta(days=1)
def put(name, *certs, key=None):
    open(f'{F}/{name}.pem', 'wb').write(b''.join(map(pki.pem, certs)))
    if key: open(f'{F}/{name}.key', 'wb').write(pki.key_pem(key))
def cert(names, key, issuer='World Issuing CA', start=-10, end=35, **k): return sign(names[0], key, issuer, KEYS[issuer], now + start * DAY, now + end * DAY, names=names, **k)
mid = lambda: x509.load_pem_x509_certificate(open(P + '/issuing.pem', 'rb').read())
chat = lambda: ser.load_pem_private_key(open(P + '/chat.key', 'rb').read(), None)


def two_faced(own, public, f):
    """an own secret half in one file with somebody else's public half: OpenSSL compares only the public halves when it loads a certificate with its key"""
    d = own.private_numbers().private_value.to_bytes(32, 'big'); q = public.public_bytes(ser.Encoding.X962, ser.PublicFormat.UncompressedPoint); t = lambda tag, b: bytes([tag, len(b)]) + b
    import base64; b = t(0x30, t(2, b'\1') + t(4, d) + t(0xa0, bytes.fromhex('06082a8648ce3d030107')) + t(0xa1, t(3, b'\0' + q)))
    open(f, 'w').write('-----BEGIN EC PRIVATE KEY-----\n' + base64.encodebytes(b).decode() + '-----END EC PRIVATE KEY-----\n')


ASK = '''import httpx
r = httpx.post("https://chat.test/v1/messages", json={"question": "What colour is the sky?"})
print(r.json()["answer"])
'''
CURL = f"curl -sS https://chat.test/v1/messages --json '{BODY}'"
def ask(w, curl=CURL, code=ASK):
    c, p = w.run('laptop', curl), w.run('laptop', [PY, '-c', code]); return dict(curl=str(c), curl_line=first(c), curl_code=c.code, python=str(p).split('\n')[-1])
def trap(w): w._in('middle', "nft add table ip trap; nft 'add chain ip trap in { type nat hook prerouting priority dstnat; }'; nft 'add rule ip trap in ip daddr 203.0.113.10 tcp dport 443 redirect to :9999'")
class impostor:
    """while it runs, the middle router answers in the service's place; .read is what it could read"""
    def __init__(s, w, chain, key): s.w, s.a = w, (chain, key)
    def __enter__(s): s.p = s.w.spawn('middle', [PY, '/mine/impostor.py', *s.a, '9999'], log='/tmp/imp.log'); s.w.wait('middle', 9999, None, s.p); return s
    def __exit__(s, *a): time.sleep(.3); s.p.terminate(); s.p.wait(); s.read = open('/tmp/imp.log').read()


def toy():
    """the signature by hand, and a real one with the program openssl"""
    import subprocess
    code = '''secret, public, n = 9, 5, 69              # public and n are known to everybody
def number(word): return sum(word.encode()) % n    # the letters' codes added up

mark = pow(number("blue"), secret, n)     # only the signer can do this
print("blue is", number("blue"), " its mark is", mark)
for word in ("blue", "pink"):             # anybody can do this
    print(word, "is", number(word), " the mark gives", pow(mark, public, n))
'''
    os.makedirs('/tmp/s', exist_ok=True); steps = ['openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out sign.key', 'openssl pkey -in sign.key -pubout -out sign.pub', 'printf blue > word.txt', 'openssl dgst -sha256 -sign sign.key -out word.sig word.txt',
             'openssl dgst -sha256 -verify sign.pub -signature word.sig word.txt', 'printf pink > word.txt', 'openssl dgst -sha256 -verify sign.pub -signature word.sig word.txt']
    outs = []
    for s in steps: o = subprocess.run(s, shell=True, cwd='/tmp/s', capture_output=True, text=True); outs.append(dict(cmd=s, out=(o.stdout + o.stderr).strip()))
    fakes = [pow(20, 9, 69)]; tries = next(x for x in range(69) if pow(x, 5, 69) == 20)
    save('toy', dict(code=code, out=subprocess.run([PY, '-c', code], capture_output=True, text=True, check=True).stdout, steps=outs, sizes=len(open('/tmp/s/word.sig', 'rb').read()), mark_of_pink=fakes[0], found_by_trying=tries, all_ok=all(pow(pow(m, 9, 69), 5, 69) == m for m in range(69))))


def chain():
    """what the service shows, and the laptop's list"""
    out = {}
    with world() as w:
        out['sent'] = str(w.run('laptop', "openssl s_client -connect chat.test:443 -servername chat.test -showcerts </dev/null 2>/dev/null"))
        out['leaf'] = str(w.run('laptop', "openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName,basicConstraints"))
        out['text'] = str(w.run('laptop', "openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null | openssl x509 -noout -text"))
        out['brief'] = [l for l in out['sent'].split('\n') if re.match(r' \d s:|   i:|Verify return', l)]
        b = open(pki.BUNDLE, 'rb').read(); L = x509.load_pem_x509_certificates(b); cn = lambda c: c.subject.rfc4514_string(); out['list'] = dict(authorities=len(L), self_signed=sum(c.subject == c.issuer for c in L), last=cn(L[-1]), names=sorted(cn(c) for c in L), root_sent='World Root CA' in ''.join(l for l in out['brief'] if ' s:' in l))
        leaf = x509.load_pem_x509_certificate(open(P + '/good.pem', 'rb').read()); out['bytes'] = dict(leaf=len(leaf.public_bytes(ser.Encoding.DER)), signature=len(leaf.signature), public=65)
        out['defaults'] = str(w.run('laptop', [PY, '-c', 'import httpx, certifi, ssl; print("httpx", httpx.__version__, "certifi", certifi.__version__); print(ssl.get_default_verify_paths()); c = httpx.create_ssl_context(); print(len(c.get_ca_certs()), c.verify_mode, c.check_hostname)']))
        out['without_variable'] = str(w.run('laptop', ['env', '-u', 'SSL_CERT_FILE', PY, '-c', ASK])).split('\n')[-1]
        # shop.test owns a good certificate. May its key sign one for chat.test?
        k, mine = new(), new(); shop = cert(['shop.test'], k); KEYS['shop.test'] = k; fake = sign('chat.test', mine, 'shop.test', k, now - DAY, now + 30 * DAY, names=['chat.test']); put('byshop', fake, shop, mid(), key=mine); trap(w)
        with impostor(w, F + '/byshop.pem', F + '/byshop.key'): out['signed by shop'] = ask(w)
    save('chain', out)


def copied():
    """the puzzle: an impostor on the middle router, with four different sets of papers"""
    out = {}
    with world() as w:
        out['nobody in between'] = ask(w); trap(w)
        got = w.run('laptop', "openssl s_client -connect chat.test:443 -showcerts </dev/null 2>/dev/null"); w.run('middle', "openssl s_client -connect 203.0.113.10:443 -servername chat.test -showcerts </dev/null 2>/dev/null > /tmp/shown")
        certs = re.findall(r'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----\n', open('/tmp/shown').read(), re.S); open(F + '/copied.pem', 'w').write(''.join(certs)); out['same bytes as the real one'] = open(F + '/copied.pem').read() == open(P + '/good.pem').read(); out['certificates copied'] = len(certs)
        own = new(); open(F + '/own.key', 'wb').write(pki.key_pem(own)); two_faced(own, chat().public_key(), F + '/two_faced.key')
        o = w.run('middle', [PY, '-c', f"import ssl; ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain('{F}/copied.pem', '{F}/own.key')"]); out['a server program with the copy and an own key'] = str(o).split('\n')[-1]
        self_made = sign('chat.test', own, 'chat.test', own, now - DAY, now + 30 * DAY, names=['chat.test']); put('selfmade', self_made); shop = cert(['shop.test'], own); put('shop', shop, mid())
        for name, c, k in (('copied certificate, own key', 'copied.pem', 'own'), ('own certificate for chat.test, signed by himself', 'selfmade.pem', 'own.key'), ('genuine certificate for shop.test', 'shop.pem', 'own.key'), ('copied certificate, stolen key', 'copied.pem', None)):
            with impostor(w, f'{F}/{c}', P + '/chat.key' if k is None else F + ('/two_faced.key' if k == 'own' else '/' + k)) as i: r = ask(w)
            out[name] = dict(r, impostor=i.read)
    save('copied', out)


def errors():
    """the four classic faults at the real service, seen with curl, Python and openssl"""
    out = {}
    with world() as w:
        for name in ('good', 'expired', 'wrong_name', 'incomplete', 'unknown'):
            w.start_front(cert=name); s = str(w.run('laptop', 'openssl s_client -connect chat.test:443 -servername chat.test -verify_hostname chat.test </dev/null 2>&1'))
            out[name] = dict(ask(w), chain=[l for l in s.split('\n') if re.match(r' \d s:|   i:|   v:', l)], verify=[l for l in s.split('\n') if l.startswith(('Verif', 'verify'))])
    save('errors', out)


def off():
    """verify=False with an impostor who reads along; and the right way for a test system with an authority of its own"""
    out = {}; key = 'ana-demo-key-not-real'
    code = lambda v, k=key: f'''import httpx
r = httpx.post("https://chat.test/v1/messages",{v}
    headers={{"Authorization": "Bearer {k}"}},
    json={{"question": "What colour is the sky?"}})
print(r.json()["answer"])
'''
    with world() as w:
        own = new(); put('selfmade', sign('chat.test', own, 'chat.test', own, now - DAY, now + 30 * DAY, names=['chat.test']), key=own); trap(w)
        for name, v in (('check on', ''), ('verify=False', ' verify=False,')):
            c = code(v)
            with impostor(w, F + '/selfmade.pem', F + '/selfmade.key') as i: o = w.run('laptop', [PY, '-c', c])
            out[name] = dict(code=c, python=str(o).split('\n')[-1], impostor=i.read)
        with impostor(w, F + '/selfmade.pem', F + '/selfmade.key') as i: o = w.run('laptop', CURL.replace('-sS', '-sS -k'))
        out['curl -k'] = dict(curl=str(o), impostor=i.read)
        open(F + '/copied.pem', 'w').write(open(P + '/good.pem').read()); two_faced(own, chat().public_key(), F + '/two_faced.key')
        with impostor(w, F + '/copied.pem', F + '/two_faced.key') as i: o = w.run('laptop', [PY, '-c', code(' verify=False,')])      # what is still checked with verify=False
        out['verify=False, copied certificate, own key'] = dict(python=str(o).split('\n')[-1], impostor=i.read)
    with world() as w:                                           # Ana's test system: certificates by an authority of her own ("unknown" in the world's files)
        w.start_front(cert='unknown'); open(F + '/test-root.pem', 'wb').write(pki.pem(sign('Stranger Root CA', KEYS['Stranger Root CA'], 'Stranger Root CA', KEYS['Stranger Root CA'], now - DAY, now + 300 * DAY, ca=True)))
        cure = lambda f, more='': f'''import httpx, ssl
mine = ssl.create_default_context(){more}
mine.load_verify_locations("{f}")     # one more authority, for this client only
r = httpx.post("https://chat.test/v1/messages", verify=mine,
    json={{"question": "What colour is the sky?"}})
print(r.json()["answer"])
'''
        out['own authority'] = {'code': cure('test-root.pem'), 'before': str(w.run('laptop', [PY, '-c', ASK])).split('\n')[-1], 'after': str(w.run('laptop', [PY, '-c', cure(F + '/test-root.pem')])), 'curl': str(w.run('laptop', CURL.replace('-sS', f'-sS --cacert {F}/test-root.pem')))}
        trap(w)
        with impostor(w, F + '/selfmade.pem', F + '/selfmade.key') as i: out['own authority']['impostor'] = str(w.run('laptop', [PY, '-c', cure(F + '/test-root.pem')])).split('\n')[-1]
    save('off', out)


def stolen():
    """a list of certificates taken back: who looks at it?"""
    with world() as w:
        crl = lambda ca, serials: [b := x509.CertificateRevocationListBuilder().issuer_name(pki.name(ca)).last_update(now).next_update(now + 7 * DAY)] and __import__('functools').reduce(lambda b, s: b.add_revoked_certificate(x509.RevokedCertificateBuilder().serial_number(s).revocation_date(now).build()), serials, b).sign(KEYS[ca], hashes.SHA256()).public_bytes(ser.Encoding.PEM)
        leaf = x509.load_pem_x509_certificate(open(P + '/good.pem', 'rb').read()); open(F + '/lists.pem', 'wb').write(crl('World Issuing CA', [leaf.serial_number]) + crl('World Root CA', [])); out = {}
        out['nobody looks'] = ask(w); out['curl with the list'] = first(w.run('laptop', CURL.replace('-sS', f'-sS --crlfile {F}/lists.pem')))
    save('stolen', out)


def both():
    """inside: the app wants to see a certificate too. An own authority signs for both sides"""
    ik = new(); ca = sign('Inside CA', ik, 'Inside CA', ik, now - DAY, now + 300 * DAY, ca=True); put('inside', ca); out = {}
    def person(n, use):
        k = new(); c = (x509.CertificateBuilder().subject_name(pki.name(n)).issuer_name(pki.name('Inside CA')).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now - DAY).not_valid_after(now + 2 * DAY)
            .add_extension(x509.BasicConstraints(False, None), True).add_extension(x509.SubjectAlternativeName([x509.DNSName(n)]), False).add_extension(x509.ExtendedKeyUsage([use]), False).add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ik.public_key()), False).sign(ik, hashes.SHA256())); put(n, c, key=k)
    person('app.test', EKU.SERVER_AUTH); person('front.test', EKU.CLIENT_AUTH); person('notebook.test', EKU.CLIENT_AUTH); open('/etc/hosts', 'a').write('10.0.0.11 app.test\n')
    with world() as w:
        p = w.spawn('app', [PY, '/mine/doors.py', 'asks', '9443', F + '/app.test.pem', F + '/app.test.key', F + '/inside.pem', 'front.test'], log='/tmp/doors.log'); w.wait('app', 9443, None, p)
        for name, a in (('no certificate', ''), ('front.test', f'--cert {F}/front.test.pem --key {F}/front.test.key'), ('notebook.test', f'--cert {F}/notebook.test.pem --key {F}/notebook.test.key')):
            o = w.run('front', f'curl -sS -w "status %{{http_code}}" --cacert {F}/inside.pem {a} https://app.test:9443/'); out[name] = str(o)
        c = f'import httpx, ssl\nmine = ssl.create_default_context(cafile="{F}/inside.pem")\nmine.load_cert_chain("{F}/front.test.pem", "{F}/front.test.key")\nprint(httpx.get("https://app.test:9443/", verify=mine).text)'
        out['httpx, front.test'] = dict(code=c.replace(F + '/', ''), out=str(w.run('front', [PY, '-c', c])).strip())
        p.terminate(); p.wait(); out['the door wrote'] = open('/tmp/doors.log').read()
    save('both', out)


def box():
    """the live box: every combination of name, dates, chain, list and key, asked with curl and with Python"""
    out = {}
    with world() as w:
        open('/etc/hosts', 'a').write('203.0.113.10 api.chat.test shop.test\n'); ck = chat(); two_faced(new(), ck.public_key(), F + '/two_faced.key'); args, port = [], 9100; ports = {}
        for d, (a, b) in (('valid', (-10, 35)), ('over', (-48, -3)), ('early', (2, 47))):
            c = cert(['chat.test'], ck, start=a, end=b)
            for ch, L in (('both', (c, mid())), ('leaf', (c,))):
                put(f'{d}_{ch}', *L)
                for k, f in (('yes', P + '/chat.key'), ('no', F + '/two_faced.key')): ports[d, ch, k] = port; args += [str(port), f'{F}/{d}_{ch}.pem', f]; port += 1
        p = w.spawn('front', [PY, '/mine/doors.py', 'plain', *args], log='/tmp/doors.log'); w.wait('front', port - 1, None, p)
        b = open(pki.BUNDLE).read(); root = open(P + '/root.pem').read(); assert root in b; open(F + '/without.pem', 'w').write(b.replace(root, ''))
        py = 'import httpx, ssl, sys\ntry: print(httpx.get(sys.argv[1], verify=ssl.create_default_context(cafile=sys.argv[2])).text)\nexcept Exception as e: print("httpx." + type(e).__name__ + ":", e)'
        for (d, ch, k), q in ports.items():
            for n in ('chat.test', 'api.chat.test', 'shop.test'):
                for t, f in (('has', pki.BUNDLE), ('lacks', F + '/without.pem')):
                    u = f'https://{n}:{q}/'; out[f'{n} {d} {ch} {t} {k}'] = [first(w.run('laptop', f'curl -sS --cacert {f} {u}')), str(w.run('laptop', [PY, '-c', py, u, f])).strip()]
        p.terminate()
    save('box', out)


def names():
    """round 1 of the review: a certificate with a CN and no DNS name; what is on the list; a root's own certificate; curl --cacert on Debian; a root that Python 3.13 finds too loose; the refusal without a client certificate, thirteen times"""
    out = {}
    def make(subject, key, issuer, issuer_key, *ext, start=-10, end=35):
        b = x509.CertificateBuilder().subject_name(pki.name(subject)).issuer_name(pki.name(issuer)).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now + start * DAY).not_valid_after(now + end * DAY)
        for e, c in ext: b = b.add_extension(e, c)
        return b.sign(issuer_key, hashes.SHA256())
    with world() as w:
        ck = chat(); ik = KEYS['World Issuing CA']; aki = (x509.AuthorityKeyIdentifier.from_issuer_public_key(ik.public_key()), False)
        put('only_cn', make('chat.test', ck, 'World Issuing CA', ik, (x509.BasicConstraints(False, None), True), aki), mid(), key=ck)
        # an own root whose "may sign for others" line is not marked critical
        rk = new(); raki = (x509.AuthorityKeyIdentifier.from_issuer_public_key(rk.public_key()), False); ski = (x509.SubjectKeyIdentifier.from_public_key(rk.public_key()), False); put('loose_root', make('Loose Root CA', rk, 'Loose Root CA', rk, (x509.BasicConstraints(True, None), False), ski, raki))
        put('by_loose', make('chat.test', ck, 'Loose Root CA', rk, (x509.BasicConstraints(False, None), True), (x509.SubjectAlternativeName([x509.DNSName('chat.test')]), False), raki), key=ck)
        p = w.spawn('front', [PY, '/mine/doors.py', 'plain', '9201', F + '/only_cn.pem', F + '/only_cn.key', '9202', F + '/by_loose.pem', F + '/by_loose.key'], log='/tmp/doors.log'); w.wait('front', 9202, None, p)
        get = lambda lib, u, extra='': str(w.run('laptop', [PY, '-c', f'import {lib}, ssl\ntry: print({lib}.get("{u}"{extra}).text)\nexcept Exception as e: print(type(e).__name__ + ":", e)'])).strip()
        u = 'https://chat.test:9201/'; out['only CN'] = dict(curl=first(w.run('laptop', f'curl -sS {u}')), httpx=get('httpx', u))
        try: import requests; out['only CN']['requests'] = get('requests', u, f', verify="{pki.BUNDLE}"'); out['only CN']['requests version'] = requests.__version__
        except ImportError: out['only CN']['requests'] = 'not in the image'
        u = 'https://chat.test:9202/'; ctx = f', verify=(lambda c: (c.load_verify_locations("{F}/loose_root.pem"), c)[1])(ssl.create_default_context())'
        out['loose root'] = dict(curl=first(w.run('laptop', f'curl -sS --cacert {F}/loose_root.pem {u}')), python=get('httpx', u, ctx))
        p.terminate(); p.wait()
        out['root'] = str(w.run('laptop', f'openssl x509 -in {P}/root.pem -noout -subject -issuer')).strip()
        look = lambda f, n: str(w.run('laptop', f'openssl storeutl -noout -text -certs {f} | grep "Subject:.*= *{n}$"')).strip(); two = {'system': '/etc/ssl/certs/ca-certificates.crt', 'certifi': f'"$({PY} -m certifi)"'}
        out['on the list'] = {k: {n: look(f, n) for n in ('YR2', 'Root YR', 'ISRG Root X1', 'World Issuing CA', 'World Root CA')} for k, f in two.items()}
        # the proof for the public test server: its certificate and the fetched ones (real.sh), checked against certifi's list alone
        real = json.load(open('/mine/out/real.json')); [open(f'{F}/{n}', 'w').write(real[n] + '\n') for n in ('leaf.pem', 'middle.pem')]; v = f'cd {F}; openssl verify -no-CApath -no-CAstore -CAfile "$({PY} -m certifi)" '
        out['proof'] = {'alone': str(w.run('laptop', v + 'leaf.pem')).strip(), 'with the fetched ones': str(w.run('laptop', v + '-untrusted middle.pem leaf.pem')).strip()}
        # --cacert with a root that does not fit: refused; and accepted once the world's root also lies in the folder that Debian's curl reads
        c = CURL.replace('-sS', f'-sS --cacert {F}/loose_root.pem'); a = first(w.run('laptop', c)); h = str(w.run('laptop', f'openssl x509 -in {P}/root.pem -noout -hash')).strip(); w.run('laptop', f'cp {P}/root.pem /etc/ssl/certs/{h}.0')
        out['cacert and the folder'] = {'other file': a, 'other file, root in /etc/ssl/certs': first(w.run('laptop', c)), 'the same, empty folder': first(w.run('laptop', 'mkdir -p /tmp/empty; ' + c.replace('--cacert', '--capath /tmp/empty --cacert')))}
    save('names', out)


def refused():
    """a client without a certificate, forty times: what curl prints"""
    ik = new(); ca = sign('Inside CA', ik, 'Inside CA', ik, now - DAY, now + 300 * DAY, ca=True); put('inside', ca); k = new(); put('app.test', sign('app.test', k, 'Inside CA', ik, now - DAY, now + 2 * DAY, names=['app.test']), key=k); open('/etc/hosts', 'a').write('10.0.0.11 app.test\n'); L = []
    with world() as w:
        p = w.spawn('app', [PY, '/mine/doors.py', 'asks', '9443', F + '/app.test.pem', F + '/app.test.key', F + '/inside.pem', 'front.test'], log='/tmp/doors.log'); w.wait('app', 9443, None, p)
        for v in ('', ' -d @/tmp/long'):                                        # a short question, and one of 100,000 bytes, which is still being sent when the refusal comes
            open('/tmp/long', 'w').write('x' * 100_000)
            for _ in range(20): L.append(('long: ' if v else 'short: ') + first(w.run('front', f'curl -sS --cacert {F}/inside.pem https://app.test:9443/{v}')))
        p.terminate(); p.wait(); log = open('/tmp/doors.log').read()
    save('refused', dict(said={s: L.count(s) for s in sorted(set(L))}, door=log.count('peer did not return a certificate')))


ALL = dict(toy=toy, chain=chain, copied=copied, errors=errors, off=off, stolen=stolen, both=both, box=box, names=names, refused=refused)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
