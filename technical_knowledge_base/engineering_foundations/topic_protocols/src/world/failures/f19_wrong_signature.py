"""Lesson 16: a token signed with somebody else's key, and one that says "no signature needed"."""
from fail import *
import jwt
from cryptography.hazmat.primitives.asymmetric import ec
head(16, 'a wrong signature')
with World('login', 'calendar') as w:
    t = int(time.time()); c = {'iss': 'https://login.test', 'sub': 'ana', 'aud': 'https://calendar.test', 'client_id': 'chat-app', 'scope': 'calendar.read calendar.write', 'iat': t, 'exp': t + 300}; h = {'typ': 'at+jwt', 'kid': 'login-1'}
    for name, tok in (('FORGED', jwt.encode(c, ec.generate_private_key(ec.SECP256R1()), 'ES256', h)), ('UNSIGNED', jwt.encode(c, None, 'none', h))): w.show('laptop', f"curl -si https://calendar.test/events -H 'authorization: Bearer {tok}'", label=f'curl -i https://calendar.test/events -H "Authorization: Bearer ${name}"')
