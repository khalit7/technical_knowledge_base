"""Records what PyJWT says to every token of the live box, with the check() of checker.py: out/box.json.  S=box.py sh lesson15/run.sh"""
import base64, contextlib, hashlib, hmac, io, json, time
import jwt
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
with contextlib.redirect_stdout(io.StringIO()): import checker as K
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
SPEC = dict(content=['ana', 'ben'], end=['later', '5', '60', 'none'], aud=['chat', 'calendar'], how=['ES256 own', 'ES256 other', 'none', 'HS256'])
def make(content, end, aud, how):
    now = int(time.time()); c = dict(K.good, aud=f'https://{aud}.test', exp=now + {'later': 300, '5': -5, '60': -60, 'none': 0}[end])
    if end == 'none': del c['exp']
    if how == 'none': t = jwt.encode(c, None, 'none')
    elif how == 'HS256':                                    # the login server's public half, which everybody has, used as if it were a shared secret
        text = b64(b'{"alg":"HS256","typ":"JWT"}') + '.' + b64(json.dumps(c, separators=(',', ':')).encode()); t = text + '.' + b64(hmac.new(K.login_key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo), text.encode(), hashlib.sha256).digest())
    else: t = jwt.encode(c, K.login_key if how.endswith('own') else K.other_key, 'ES256')
    if content == 'ben': h, p, s = t.split('.'); t = '.'.join([h, b64(base64.urlsafe_b64decode(p + '=' * (-len(p) % 4)).replace(b'"ana"', b'"ben"')), s])      # changed after signing
    return t
R = {}
for a in SPEC['content']:
    for e in SPEC['end']:
        for d in SPEC['aud']:
            for h in SPEC['how']:
                t = make(a, e, d, h)
                try: r = 'accepted: ' + K.check(t)['sub']
                except jwt.InvalidTokenError as x: r = f'{type(x).__name__}: {x}'
                p = t.split('.'); R['|'.join([a, e, d, h])] = dict(says=r, header=json.loads(base64.urlsafe_b64decode(p[0] + '==')), sub=json.loads(base64.urlsafe_b64decode(p[1] + '=' * (-len(p[1]) % 4)))['sub'], signature=len(base64.urlsafe_b64decode(p[2] + '==')))
json.dump(dict(spec=SPEC, results=R), open('/out/box.json', 'w'), indent=0); from collections import Counter; print(len(R), Counter(r['says'] for r in R.values()))
