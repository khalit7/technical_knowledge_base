"""The world's own certificate authority. Everything is made new in each container; no key is ever kept.
root ("World Root CA", trusted by every computer) signs an intermediate ("World Issuing CA"), which signs the servers' certificates."""
import datetime as dt, os
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID

DAY = dt.timedelta(days=1)
BUNDLE = '/etc/ssl/certs/ca-certificates.crt'
name = lambda s: x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, s)])
pem = lambda c: c.public_bytes(ser.Encoding.PEM)
key_pem = lambda k: k.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption())


def sign(subject, key, issuer, issuer_key, start, end, ca=False, names=(), path=None):
    b = (x509.CertificateBuilder().subject_name(name(subject)).issuer_name(name(issuer)).public_key(key.public_key()).serial_number(x509.random_serial_number())
         .not_valid_before(start).not_valid_after(end).add_extension(x509.BasicConstraints(ca, path), True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
         .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_key.public_key()), False)
         .add_extension(x509.KeyUsage(not ca, False, False, False, False, ca, ca, False, False), True))
    if names: b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(n) for n in names]), False)
    if not ca: b = b.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False)
    return b.sign(issuer_key, hashes.SHA256())


def make(d):
    if os.path.exists(d + '/chat.key'): return
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0); new = lambda: ec.generate_private_key(ec.SECP256R1())
    rk, ik, ck, sk, sik = new(), new(), new(), new(), new()
    root = sign('World Root CA', rk, 'World Root CA', rk, now - 400 * DAY, now + 3650 * DAY, ca=True)
    mid = sign('World Issuing CA', ik, 'World Root CA', rk, now - 200 * DAY, now + 1000 * DAY, ca=True, path=0)
    leaf = lambda names, start, end: sign(names[0], ck, 'World Issuing CA', ik, start, end, names=names)
    good = leaf(['chat.test'], now - 10 * DAY, now + 35 * DAY)
    stranger = sign('Stranger Root CA', sk, 'Stranger Root CA', sk, now - 400 * DAY, now + 3650 * DAY, ca=True)
    smid = sign('Stranger Issuing CA', sik, 'Stranger Root CA', sk, now - 200 * DAY, now + 1000 * DAY, ca=True, path=0)
    chains = {'good': [good, mid], 'expired': [leaf(['chat.test'], now - 48 * DAY, now - 3 * DAY), mid], 'wrong_name': [leaf(['shop.test'], now - 10 * DAY, now + 35 * DAY), mid],
              'incomplete': [good], 'unknown': [sign('chat.test', ck, 'Stranger Issuing CA', sik, now - 10 * DAY, now + 35 * DAY, names=['chat.test']), smid]}
    for k, c in chains.items(): open(f'{d}/{k}.pem', 'wb').write(b''.join(map(pem, c)))
    for host in ('login.test', 'tools.test', 'calendar.test', 'painter.test', 'customer.test'):
        k = new(); open(f'{d}/{host}.key', 'wb').write(key_pem(k)); open(f'{d}/{host}.pem', 'wb').write(pem(sign(host, k, 'World Issuing CA', ik, now - 10 * DAY, now + 35 * DAY, names=[host])) + pem(mid))
    open(d + '/root.pem', 'wb').write(pem(root)); open(d + '/issuing.pem', 'wb').write(pem(mid)); open(d + '/chat.key', 'wb').write(key_pem(ck))
    open(BUNDLE, 'ab').write(pem(root))                        # every computer of the world trusts this root


def server_tls(host, d='/run/world/pki', alpn=('http/1.1',)):
    import ssl
    c = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH); c.load_cert_chain(f'{d}/{host}.pem', f'{d}/{host}.key'); c.set_alpn_protocols(list(alpn)); return c
